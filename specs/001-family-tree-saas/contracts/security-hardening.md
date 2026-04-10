# 安全加固方案：多家族族谱 SaaS 平台

**日期**: 2026-04-10 | **版本**: v1.0
**评审依据**: 资深架构师评审建议

## 安全原则

1. **纵深防御**: 多层安全防护，单一失效不影响整体安全
2. **最小权限原则**: 用户只拥有必要权限
3. **安全默认**: 默认设置偏向安全，而非便利
4. **可审计**: 所有关键操作可追溯
5. **零信任**: 不信任任何输入或请求

## 认证和授权增强

### 1. JWT 设备绑定和IP验证

**当前问题**: 简单刷新 token，如果 refresh token 被盗，攻击者可以无限刷新

**解决方案**:

```python
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel

class RefreshToken(BaseModel):
    """Refresh Token 模型"""
    token: str  # 唯一token
    user_id: UUID
    device_id: str  # 设备标识
    device_name: str  # 设备名称（iOS/Android/Chrome等）
    ip_address: str  # IP地址
    user_agent: str  # User-Agent
    location: Optional[str]  # 地理位置（可选）
    expires_at: datetime  # 过期时间
    last_used_at: datetime  # 最后使用时间
    is_revoked: bool = False  # 是否已撤销

class DeviceInfo(BaseModel):
    """用户设备信息"""
    device_id: str  # 设备唯一标识
    user_id: UUID
    device_name: str
    device_type: str  # mobile/desktop/tablet
    os: str  # iOS/Android/Windows/macOS/Linux
    os_version: str
    is_trusted: bool  # 是否为受信任设备
    last_active: datetime
    created_at: datetime

# Refresh Token 创建
def create_refresh_token(
    user_id: UUID,
    device_id: str,
    ip_address: str,
    user_agent: str
) -> RefreshToken:
    import secrets
    import hashlib

    # 生成随机token
    token = secrets.token_urlsafe(64)

    # 计算过期时间（30天）
    expires_at = datetime.utcnow() + timedelta(days=30)

    return RefreshToken(
        token=token,
        user_id=user_id,
        device_id=device_id,
        ip_address=ip_address,
        user_agent=user_agent,
        expires_at=expires_at,
        last_used_at=datetime.utcnow()
    )

# 刷新 Access Token 时验证
async def refresh_access_token(
    refresh_token: str,
    device_id: str,
    ip_address: str,
    db: Session
) -> dict:
    """刷新 access token"""
    # 1. 验证 refresh token
    token = db.query(RefreshToken).filter(
        RefreshToken.token == refresh_token,
        RefreshToken.is_revoked == False,
        RefreshToken.expires_at > datetime.utcnow()
    ).first()

    if not token:
        raise InvalidTokenError("Refresh token 无效或已过期")

    # 2. 验证设备和IP
    if token.device_id != device_id:
        # 安全措施：撤销所有该用户的 token
        revoke_all_user_tokens(token.user_id, db)
        raise SecurityAlertError(
            "Refresh token 来自不同设备",
            "已撤销所有 token，请重新登录"
        )

    if token.ip_address != ip_address:
        # IP 变化：可能需要额外验证
        # 发送安全通知给用户
        send_security_notification(
            user_id=token.user_id,
            message="检测到异常登录位置",
            location=get_location_from_ip(ip_address)
        )
        # 撤销旧 token，要求重新登录
        revoke_all_user_tokens(token.user_id, db)
        raise SecurityAlertError(
            "IP 地址变化",
            "为了您的账户安全，请重新登录"
        )

    # 3. 生成新的 access token
    access_token = create_access_token(token.user_id)

    # 4. 生成新的 refresh token（替换旧的）
    new_refresh_token = create_refresh_token(
        user_id=token.user_id,
        device_id=device_id,
        ip_address=ip_address,
        user_agent=token.user_agent
    )

    # 5. 标记旧 token 为已撤销
    token.is_revoked = True
    db.commit()

    # 6. 保存新 refresh token
    db.add(new_refresh_token)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token.token,
        "expires_in": 3600  # 1小时
    }

# 撤销用户所有 token
def revoke_all_user_tokens(user_id: UUID, db: Session):
    """撤销用户所有 token（安全措施）"""
    tokens = db.query(RefreshToken).filter(
        RefreshToken.user_id == user_id,
        RefreshToken.is_revoked == False
    ).all()

    for token in tokens:
        token.is_revoked = True

    db.commit()
```

### 2. 密码安全增强

**当前问题**: 只使用 bcrypt，缺少密码策略和历史记录

**解决方案**:

```python
import re
from datetime import datetime, timedelta
from typing import List

# 密码策略
class PasswordPolicy:
    MIN_LENGTH = 8
    MAX_LENGTH = 128
    REQUIRE_UPPERCASE = True
    REQUIRE_LOWERCASE = True
    REQUIRE_DIGIT = True
    REQUIRE_SPECIAL_CHAR = False  # MVP 可选
    FORBID_COMMON_PASSWORDS = True
    FORBID_USER_INFO = True

    # 常见弱密码列表（示例）
    COMMON_PASSWORDS = [
        "password", "123456", "qwerty", "abc123",
        "admin123", "12345678", "password1"
    ]

    @staticmethod
    def validate(password: str, user_info: dict = None) -> tuple[bool, List[str]]:
        """
        验证密码强度
        返回: (是否通过, 错误列表)
        """
        errors = []

        # 1. 长度检查
        if len(password) < PasswordPolicy.MIN_LENGTH:
            errors.append(f"密码长度不能少于 {PasswordPolicy.MIN_LENGTH} 位")
        elif len(password) > PasswordPolicy.MAX_LENGTH:
            errors.append(f"密码长度不能超过 {PasswordPolicy.MAX_LENGTH} 位")

        # 2. 大小写检查
        if PasswordPolicy.REQUIRE_UPPERCASE and not re.search(r'[A-Z]', password):
            errors.append("密码必须包含至少一个大写字母")

        # 3. 小写检查
        if PasswordPolicy.REQUIRE_LOWERCASE and not re.search(r'[a-z]', password):
            errors.append("密码必须包含至少一个小写字母")

        # 4. 数字检查
        if PasswordPolicy.REQUIRE_DIGIT and not re.search(r'[0-9]', password):
            errors.append("密码必须包含至少一个数字")

        # 5. 特殊字符检查（MVP 可选）
        if PasswordPolicy.REQUIRE_SPECIAL_CHAR and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append("密码必须包含至少一个特殊字符")

        # 6. 禁止常见密码
        if PasswordPolicy.FORBID_COMMON_PASSWORDS and password.lower() in PasswordPolicy.COMMON_PASSWORDS:
            errors.append("密码过于常见，请使用更复杂的密码")

        # 7. 禁止包含用户信息
        if PasswordPolicy.FORBID_USER_INFO and user_info:
            email = user_info.get("email", "").lower()
            name = user_info.get("name", "").lower()

            if email and email.split("@")[0] in password.lower():
                errors.append("密码不能包含邮箱前缀")
            if name and name in password.lower():
                errors.append("密码不能包含您的姓名")

        return (len(errors) == 0, errors)

# 密码历史
class UserPasswordHistory(BaseModel):
    """用户密码历史"""
    id: UUID
    user_id: UUID
    password_hash: str  # bcrypt 哈希
    created_at: datetime

def check_password_history(user_id: UUID, new_password_hash: str, db: Session) -> bool:
    """
    检查密码是否在最近使用的历史中
    """
    HISTORY_LIMIT = 5  # 限制最近5次

    recent_passwords = db.query(UserPasswordHistory).filter(
        UserPasswordHistory.user_id == user_id
    ).order_by(UserPasswordHistory.created_at.desc()).limit(HISTORY_LIMIT).all()

    # 检查新密码是否与最近密码相同
    for history in recent_passwords:
        if bcrypt.checkpw(new_password_hash.encode(), history.password_hash):
            return False  # 密码已使用过

    return True  # 密码可用

def save_password_history(user_id: UUID, password_hash: str, db: Session):
    """保存密码到历史记录"""
    history = UserPasswordHistory(
        user_id=user_id,
        password_hash=password_hash
    )

    db.add(history)

    # 只保留最近10次密码
    histories = db.query(UserPasswordHistory).filter(
        UserPasswordHistory.user_id == user_id
    ).order_by(UserPasswordHistory.created_at.desc()).limit(10).all()

    if len(histories) >= 10:
        # 删除最旧的记录
        db.delete(histories[-1])

    db.commit()

# 设置密码时验证
def set_user_password(
    user_id: UUID,
    new_password: str,
    db: Session,
    user_info: dict = None
) -> None:
    """设置用户密码（包含所有验证）"""
    # 1. 验证密码策略
    is_valid, errors = PasswordPolicy.validate(new_password, user_info)

    if not is_valid:
        raise PasswordValidationError(
            message="密码不符合安全要求",
            errors=errors
        )

    # 2. 检查密码历史
    new_password_hash = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt())

    if not check_password_history(user_id, new_password_hash, db):
        raise PasswordReuseError("不能使用最近5次使用过的密码")

    # 3. 更新用户密码
    user = db.query(User).filter(User.id == user_id).first()
    user.password_hash = new_password_hash
    user.password_changed_at = datetime.utcnow()
    db.commit()

    # 4. 保存到历史记录
    save_password_history(user_id, new_password_hash, db)

    # 5. 撤销所有 refresh token（强制重新登录）
    revoke_all_user_tokens(user_id, db)

    # 6. 发送密码更改通知
    send_password_change_notification(user_id)
```

### 3. 登录失败限制和账户锁定

```python
from datetime import datetime, timedelta
from typing import Optional

# 登录失败配置
LOGIN_FAILURE_CONFIG = {
    "MAX_ATTEMPTS": 5,  # 最大失败次数
    "LOCKOUT_DURATION_MINUTES": 30,  # 锁定时长（分钟）
    "RESET_DURATION_MINUTES": 15,  # 重置失败次数的时间窗口
}

class LoginAttempt(BaseModel):
    """登录尝试记录"""
    id: UUID
    user_id: UUID
    ip_address: str
    attempt_count: int  # 失败次数
    last_attempt_at: datetime
    is_locked: bool = False
    locked_until: Optional[datetime] = None
    device_id: str  # 设备ID
    location: Optional[str]  # 地理位置

def check_login_attempt(
    user_id: UUID,
    ip_address: str,
    device_id: str,
    db: Session
) -> tuple[bool, Optional[str]]:
    """
    检查是否允许登录
    返回: (是否允许, 锁定原因)
    """
    # 1. 查找最近的登录尝试记录
    attempt = db.query(LoginAttempt).filter(
        LoginAttempt.user_id == user_id,
        LoginAttempt.ip_address == ip_address,
        LoginAttempt.device_id == device_id
    ).order_by(LoginAttempt.last_attempt_at.desc()).first()

    if not attempt:
        # 首次尝试，允许登录
        return (True, None)

    # 2. 检查是否在锁定时间窗口内
    time_since_last_attempt = (datetime.utcnow() - attempt.last_attempt_at).total_seconds()
    reset_window = LOGIN_FAILURE_CONFIG["RESET_DURATION_MINUTES"] * 60

    if time_since_last_attempt > reset_window:
        # 超过重置窗口，重置失败次数
        attempt.attempt_count = 1
        attempt.last_attempt_at = datetime.utcnow()
        attempt.is_locked = False
        attempt.locked_until = None
        db.commit()
        return (True, None)

    # 3. 检查是否被锁定
    if attempt.is_locked:
        if attempt.locked_until and attempt.locked_until > datetime.utcnow():
            remaining_time = (attempt.locked_until - datetime.utcnow()).total_seconds()
            return (False, f"账户已锁定，请在 {remaining_time // 60} 分钟后重试")

    # 4. 检查失败次数是否超过限制
    if attempt.attempt_count >= LOGIN_FAILURE_CONFIG["MAX_ATTEMPTS"]:
        # 超过限制，锁定账户
        lockout_duration = LOGIN_FAILURE_CONFIG["LOCKOUT_DURATION_MINUTES"] * 60
        attempt.is_locked = True
        attempt.locked_until = datetime.utcnow() + timedelta(minutes=LOGIN_FAILURE_CONFIG["LOCKOUT_DURATION_MINUTES"])
        db.commit()

        # 发送账户锁定通知
        send_account_lockout_notification(user_id)

        return (False, f"登录失败次数过多，账户已锁定 {LOGIN_FAILURE_CONFIG['LOCKOUT_DURATION_MINUTES']} 分钟")

    # 5. 允许登录（失败次数未超限）
    return (True, None)

def record_login_success(user_id: UUID, ip_address: str, device_id: str, db: Session):
    """记录登录成功"""
    # 重置失败计数
    attempt = db.query(LoginAttempt).filter(
        LoginAttempt.user_id == user_id,
        LoginAttempt.ip_address == ip_address,
        LoginAttempt.device_id == device_id
    ).first()

    if attempt:
        attempt.attempt_count = 0
        attempt.is_locked = False
        attempt.locked_until = None
        attempt.last_attempt_at = datetime.utcnow()
        db.commit()

def record_login_failure(user_id: UUID, ip_address: str, device_id: str, db: Session):
    """记录登录失败"""
    attempt = db.query(LoginAttempt).filter(
        LoginAttempt.user_id == user_id,
        LoginAttempt.ip_address == ip_address,
        LoginAttempt.device_id == device_id
    ).first()

    if not attempt:
        attempt = LoginAttempt(
            user_id=user_id,
            ip_address=ip_address,
            device_id=device_id,
            attempt_count=1,
            last_attempt_at=datetime.utcnow()
        )
        db.add(attempt)
    else:
        attempt.attempt_count += 1
        attempt.last_attempt_at = datetime.utcnow()

    db.commit()
```

## API 安全增强

### 1. API 密钥认证（企业用户）

```python
from typing import List
from datetime import datetime
import hmac
import hashlib

class APIKey(BaseModel):
    """API 密钥模型"""
    id: UUID
    user_id: UUID
    key_hash: str  # 只存储哈希，不存储明文密钥
    key_prefix: str  # 密钥前缀（用于识别，如 sk_live_xxx）
    scope: List[str]  # 权限范围，如 ["family_trees:read", "members:write"]
    rate_limit: int  # 速率限制（每分钟请求数）
    is_active: bool
    expires_at: Optional[datetime]
    created_at: datetime

# 生成 API 密钥
def generate_api_key(user_id: str) -> tuple[str, str]:
    """
    生成 API 密钥
    返回: (密钥前缀, 密钥明文)
    """
    import secrets
    import string

    # 密钥前缀（live/test）
    prefix = "sk_live_"  # 生产环境

    # 生成32字符密钥
    charset = string.ascii_letters + string.digits
    api_key_secret = ''.join(secrets.choice(charset) for _ in range(32))

    # 计算哈希（存储用）
    key_hash = hashlib.sha256(api_key_secret.encode()).hexdigest()

    return (prefix + api_key_secret[:8], api_key_secret)

# 验证 API 密钥请求
def verify_api_key_request(
    api_key: str,
    timestamp: str,
    signature: str,
    user_id: UUID,
    db: Session
) -> tuple[bool, Optional[str]]:
    """
    验证 API 密钥签名请求
    """
    # 1. 查找用户的 API 密钥
    key_obj = db.query(APIKey).filter(
        APIKey.user_id == user_id,
        APIKey.is_active == True,
        APIKey.expires_at > datetime.utcnow()
    ).first()

    if not key_obj:
        return (False, "API 密钥无效或已过期")

    # 2. 验证密钥哈希
    expected_hash = key_obj.key_hash
    provided_hash = hashlib.sha256(api_key.encode()).hexdigest()

    if expected_hash != provided_hash:
        return (False, "API 密钥签名验证失败")

    # 3. 验证时间戳（防重放攻击）
    try:
        request_time = int(timestamp)
        current_time = int(datetime.utcnow().timestamp())

        if abs(current_time - request_time) > 300:  # 5分钟
            return (False, "请求时间戳已过期")

    except ValueError:
        return (False, "无效的时间戳")

    # 4. 验证签名
    # 签名：HMAC-SHA256(api_key + timestamp + request_body)
    expected_signature = hmac.new(
        key_obj.key_hash.encode(),
        msg=api_key.encode() + timestamp.encode() + request_body.encode(),
        digestmod=hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature.encode(), signature.encode()):
        return (False, "签名验证失败")

    return (True, None)

# 使用示例
from fastapi import Header, HTTPException

async def api_request(
    api_key: str = Header(...),
    x_timestamp: str = Header(...),
    x_signature: str = Header(...),
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """带 API 密钥认证的请求处理"""
    # 验证请求
    is_valid, error = verify_api_key_request(api_key, x_timestamp, x_signature, user_id, db)

    if not is_valid:
        raise HTTPException(status_code=401, detail=error)

    # 验证权限范围
    key_obj = db.query(APIKey).filter(APIKey.user_id == user_id).first()
    # 检查当前操作是否在权限范围内
    if not check_permission(key_obj.scope, current_operation):
        raise HTTPException(status_code=403, detail="权限不足")

    # 处理请求
    return await process_request()

# 权限范围常量
API_SCOPES = {
    "family_trees:read": ["family_trees:get", "family_trees:list"],
    "family_trees:write": ["family_trees:create", "family_trees:update", "family_trees:delete"],
    "members:read": ["members:get", "members:list"],
    "members:write": ["members:create", "members:update", "members:delete"],
    "exports:all": ["exports:create", "exports:get"],
    "visualizations:all": ["visualizations:get"],
}

def check_permission(scope: List[str], operation: str) -> bool:
    """
    检查操作是否在权限范围内
    """
    for api_scope, operations in API_SCOPES.items():
        if operation in operations and api_scope in scope:
            return True
    return False
```

### 2. 敏感操作二次验证

```python
from pydantic import BaseModel
from typing import Optional

# 敏感操作列表
SENSITIVE_OPERATIONS = [
    "delete_family_tree",
    "export_family_tree",
    "delete_member",
    "change_email",
    "change_password",
    "transfer_ownership"
]

class SecondFactorRequest(BaseModel):
    """二次验证请求"""
    operation: str
    verification_code: str  # 验证码（邮箱或短信）
    verification_method: str  # email/sms/totp
    device_info: Optional[str]

async def require_second_factor(
    operation: str,
    user: User,
    db: Session
) -> bool:
    """
    检查敏感操作是否需要二次验证
    """
    # 非敏感操作，直接通过
    if operation not in SENSITIVE_OPERATIONS:
        return True

    # 受信任设备，跳过二次验证
    device = db.query(DeviceInfo).filter(
        DeviceInfo.user_id == user.id,
        DeviceInfo.is_trusted == True
    ).first()

    if device:
        return True

    # 需要二次验证
    return False

# 发送二次验证码
async def send_verification_code(user: User, method: str = "email") -> str:
    """发送验证码"""
    code = generate_verification_code()

    if method == "email":
        await send_email_verification(user.email, code)
    elif method == "sms":
        await send_sms_verification(user.phone, code)
    elif method == "totp":
        # TOTP 依赖用户配置的 MFA 应用
        pass

    # 保存验证码（有效期 5 分钟）
    await save_verification_code(user.id, code, expires_in=300)

    return code

# 验证验证码
async def verify_code(user_id: UUID, code: str, db: Session) -> bool:
    """验证验证码"""
    stored_code = await get_verification_code(user_id)

    if not stored_code:
        return False

    if stored_code.expires_at < datetime.utcnow():
        return False

    if stored_code.code != code:
        await increment_failed_attempts(user_id)
        return False

    # 验证成功，删除验证码
    await delete_verification_code(user_id)
    return True
```

## 数据加密

```python
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from typing import Any
import os

# 加密密钥管理
class EncryptionManager:
    """
    数据加密管理器
    """
    def __init__(self):
        # 从环境变量获取密钥
        master_key = os.getenv("ENCRYPTION_MASTER_KEY")
        if not master_key:
            raise ValueError("ENCRYPTION_MASTER_KEY 环境变量未设置")

        # Fernet 需要 32 字节密钥
        self.cipher = Fernet(master_key.encode())

    def encrypt(self, data: str) -> str:
        """加密字符串"""
        encrypted = self.cipher.encrypt(data.encode())
        return encrypted.decode()

    def decrypt(self, encrypted: str) -> str:
        """解密字符串"""
        decrypted = self.cipher.decrypt(encrypted.encode())
        return decrypted.decode()

    def encrypt_dict(self, data: dict) -> str:
        """加密字典为 JSON 字符串"""
        import json
        json_str = json.dumps(data)
        return self.encrypt(json_str)

    def decrypt_dict(self, encrypted: str) -> dict:
        """解密 JSON 字符串为字典"""
        import json
        json_str = self.decrypt(encrypted)
        return json.loads(json_str)

# 字段级加密装饰器
class EncryptedField:
    """加密字段类型"""
    def __init__(self, master_key: str):
        self.cipher = Fernet(master_key.encode())

    def encrypt(self, value: str) -> str:
        if value is None:
            return None
        return self.cipher.encrypt(value.encode()).decode()

    def decrypt(self, encrypted: str) -> str:
        if encrypted is None:
            return None
        return self.cipher.decrypt(encrypted.encode()).decode()

# 在数据模型中使用
from sqlalchemy import TypeDecorator, String
from sqlalchemy.ext.sqlalchemy import impl

class EncryptedString(TypeDecorator):
    """SQLAlchemy 加密字符串类型"""
    impl = String
    cacheable = True

    def __init__(self, master_key: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cipher = Fernet(master_key.encode())

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return self.cipher.encrypt(value.encode()).decode()

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return self.cipher.decrypt(value.encode()).decode()

# 使用示例
class FamilyMember(Base):
    """族谱成员模型（带加密字段）"""
    __tablename__ = "family_tree_members"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # 普通字段
    name = Column(String(255), nullable=False)
    gender = Column(String(10), nullable=False)
    birth_date = Column(Date)

    # 加密字段
    phone = Column(EncryptedString(os.getenv("ENCRYPTION_MASTER_KEY"), String(20)))
    id_card = Column(EncryptedString(os.getenv("ENCRYPTION_MASTER_KEY"), String(18)))
    address = Column(EncryptedString(os.getenv("ENCRYPTION_MASTER_KEY"), String(255)))

    # 其他敏感信息可以使用 JSONB 加密存储
    sensitive_info = Column(JSONB)  # { "financial_records": "...", "legal_documents": "..." }
```

## 审计日志增强

```python
from datetime import datetime
from typing import Any, Dict, Optional
import json

class AuditLog(BaseModel):
    """审计日志模型"""
    id: UUID
    user_id: Optional[UUID]  # 操作用户ID
    family_tree_id: Optional[UUID]  # 受影响的族谱ID
    action: str  # 操作类型
    entity_type: str  # 实体类型
    entity_id: Optional[UUID]  # 实体ID
    old_values: Optional[Dict[str, Any]]  # 修改前的值
    new_values: Optional[Dict[str, Any]]  # 修改后的值
    ip_address: Optional[str]
    user_agent: Optional[str]
    request_id: str  # 请求ID
    status: str  # success/failure
    error_code: Optional[str]  # 错误代码
    processing_time_ms: Optional[int]  # 处理时间（毫秒）
    database_query_count: Optional[int]  # 数据库查询次数
    cache_hit: Optional[bool]  # 缓存命中
    external_service_calls: Optional[int]  # 外部服务调用次数
    created_at: datetime

# 审计日志脱敏
class AuditLogSanitizer:
    """审计日志脱敏器"""

    SENSITIVE_FIELDS = [
        "password",
        "phone",
        "id_card",
        "email",
        "address",
        "financial_info"
    ]

    @staticmethod
    def sanitize(data: Dict[str, Any]) -> Dict[str, Any]:
        """脱敏敏感数据"""
        sanitized = data.copy()

        for field in AuditLogSanitizer.SENSITIVE_FIELDS:
            if field in sanitized:
                value = sanitized[field]

                if value is None:
                    continue

                # 邮箱脱敏
                if field == "email":
                    sanitized[field] = AuditLogSanitizer._mask_email(value)
                # 电话号码脱敏
                elif field == "phone":
                    sanitized[field] = AuditLogSanitizer._mask_phone(value)
                # 身份证脱敏
                elif field == "id_card":
                    sanitized[field] = AuditLogSanitizer._mask_id_card(value)
                # 地址脱敏
                elif field == "address":
                    sanitized[field] = AuditLogSanitizer._mask_address(value)
                # 其他敏感信息
                else:
                    sanitized[field] = "***"

        return sanitized

    @staticmethod
    def _mask_email(email: str) -> str:
        """邮箱脱敏 u***@example.com"""
        if "@" not in email:
            return email

        local, domain = email.rsplit("@", 1)
        masked_local = local[0] + "*" * (len(local) - 1) if len(local) > 1 else "*"
        return f"{masked_local}@{domain}"

    @staticmethod
    def _mask_phone(phone: str) -> str:
        """电话号码脱敏 138****8000"""
        if len(phone) < 7:
            return phone[:3] + "****"
        elif len(phone) == 11:
            return phone[:3] + "****" + phone[7:]
        else:
            mid_len = len(phone) // 2
            return phone[:mid_len] + "****" + phone[mid_len + 4:]

    @staticmethod
    def _mask_id_card(id_card: str) -> str:
        """身份证脱敏 320***********1234"""
        if len(id_card) != 18:
            return id_card[:4] + "*" * 14

        return id_card[:4] + "****" + id_card[-4:]

    @staticmethod
    def _mask_address(address: str) -> str:
        """地址脱敏（保留省市）"""
        parts = address.split(",")
        masked_parts = []

        for i, part in enumerate(parts):
            if i == 0:
                # 第一部分（省市）保留
                masked_parts.append(part.strip())
            else:
                # 其他部分（街道门牌号）脱敏
                masked_parts.append("****")

        return ",".join(masked_parts)

# 记录审计日志
async def log_audit_event(
    user_id: Optional[UUID],
    family_tree_id: Optional[UUID],
    action: str,
    entity_type: str,
    entity_id: Optional[UUID],
    old_values: Optional[Dict[str, Any]],
    new_values: Optional[Dict[str, Any]],
    ip_address: Optional[str],
    user_agent: Optional[str],
    request_id: str,
    status: str = "success",
    error_code: Optional[str] = None,
    processing_time_ms: Optional[int] = None,
    database_query_count: int = 0,
    cache_hit: Optional[bool] = None,
    external_service_calls: int = 0
) -> None:
    """记录审计日志"""
    # 脱敏敏感数据
    if old_values:
        old_values = AuditLogSanitizer.sanitize(old_values)
    if new_values:
        new_values = AuditLogSanitizer.sanitize(new_values)

    audit_log = AuditLog(
        user_id=user_id,
        family_tree_id=family_tree_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        old_values=old_values,
        new_values=new_values,
        ip_address=ip_address,
        user_agent=user_agent,
        request_id=request_id,
        status=status,
        error_code=error_code,
        processing_time_ms=processing_time_ms,
        database_query_count=database_query_count,
        cache_hit=cache_hit,
        external_service_calls=external_service_calls,
        created_at=datetime.utcnow()
    )

    # 保存到数据库
    db.add(audit_log)
    db.commit()

    # 如果是失败事件，发送告警
    if status == "failure":
        await send_security_alert(audit_log)
```

## 依赖安全

```python
# 定期更新依赖
# 使用 pip-audit 检查安全漏洞

# requirements.txt 指定版本
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
sqlalchemy==2.0.25
alembic==1.13.1
asyncpg==0.29.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
cryptography==41.0.7
pydantic-settings==2.1.0

# CI/CD 中添加安全检查
- name: Run pip-audit
  run: |
    pip install pip-audit
    pip-audit requirements.txt || true

- name: Check for known vulnerabilities
  run: |
    pip install safety
    safety check --json requirements.json > safety-report.json || true

- name: Fail on high severity vulnerabilities
  run: |
    python -c "import json; data=json.load(open('safety-report.json')); exit(1 if any(v['severity'] in ['high', 'critical'] for v in data) else 0)"
```

## 安全监控和告警

```python
# 安全事件监控
SECURITY_EVENTS = {
    "login_failure": "登录失败",
    "account_lockout": "账户锁定",
    "password_change": "密码修改",
    "api_key_compromise": "API 密钥泄露",
    "suspicious_activity": "可疑活动",
    "data_export": "数据导出",
    "mass_data_access": "批量数据访问",
}

# 告警阈值
ALERT_THRESHOLDS = {
    "login_failure_per_hour": 10,  # 每小时登录失败 > 10 次告警
    "api_key_usage_anomaly": 2.0,  # API 调用量突增 > 2 倍告警
    "mass_export_per_hour": 5,  # 每小时导出 > 5 次告警
}

async def check_security_events(user_id: UUID, db: Session):
    """检查安全事件"""
    # 1. 最近1小时的登录失败
    recent_failures = db.query(LoginAttempt).filter(
        LoginAttempt.user_id == user_id,
        LoginAttempt.last_attempt_at > datetime.utcnow() - timedelta(hours=1)
    ).all()

    if len(recent_failures) >= ALERT_THRESHOLDS["login_failure_per_hour"]:
        await send_security_alert(
            user_id=user_id,
            event_type="suspicious_login",
            message=f"最近1小时有 {len(recent_failures)} 次登录失败",
            severity="high"
        )

    # 2. 检查 API 调用异常
    api_usage = await get_api_usage_stats(user_id, hours=1)

    if api_usage["current"] > api_usage["average"] * ALERT_THRESHOLDS["api_key_usage_anomaly"]:
        await send_security_alert(
            user_id=user_id,
            event_type="api_usage_anomaly",
            message=f"API 调用量异常：{api_usage['current']} 调用/小时，平均 {api_usage['average']} 调用/小时",
            severity="medium"
        )

    # 3. 检查批量数据访问
    mass_operations = db.query(AuditLog).filter(
        AuditLog.user_id == user_id,
        AuditLog.action.in_(["get_members", "export_family_tree", "get_visualization"]),
        AuditLog.created_at > datetime.utcnow() - timedelta(hours=1)
    ).all()

    if len(mass_operations) >= ALERT_THRESHOLDS["mass_export_per_hour"]:
        await send_security_alert(
            user_id=user_id,
            event_type="mass_data_access",
            message=f"检测到大量数据访问操作：{len(mass_operations)} 次/小时",
            severity="critical"
        )

async def send_security_alert(
    user_id: UUID,
    event_type: str,
    message: str,
    severity: str = "medium"
):
    """发送安全告警"""
    # 1. 记录到审计日志
    await log_audit_event(
        user_id=user_id,
        action="security_alert",
        entity_type="security_event",
        old_values=None,
        new_values={
            "event_type": event_type,
            "message": message,
            "severity": severity
        },
        request_id=generate_request_id(),
        status="success"
    )

    # 2. 发送通知（邮件/短信/站内信）
    await send_notification(
        user_id=user_id,
        notification_type="security_alert",
        title="安全警告",
        body=message,
        severity=severity
    )

    # 3. 高严重性告警需要人工介入
    if severity == "critical":
        await notify_security_team(user_id, event_type, message)
```

## 实施优先级

### P0 - MVP 前（必须实施）

1. ✅ **JWT 设备和 IP 绑定**
   - Refresh Token 模型创建
   - 设备管理和信任设备配置
   - 验证和撤销逻辑实现

2. ✅ **密码安全增强**
   - 密码策略实施
   - 密码历史记录
   - 登录失败限制

3. ✅ **敏感数据加密**
   - 敏感字段加密存储
   - 审计日志脱敏

### P1 - Phase 2（建议实施）

1. ✅ **API 密钥认证**
   - 企业用户 API 密钥支持
   - 签名验证实现
   - 权限范围控制

2. ✅ **二次验证**
   - 敏感操作二次验证
   - 短信/邮箱验证码
   - TOTP 支持（可选）

3. ✅ **安全监控**
   - 安全事件检测
   - 异常行为告警
   - 审计日志分析

## 下一步行动

1. ✅ 安全加固方案文档完成
2. ⏭️ 集成到现有数据模型（添加 RefreshToken, DeviceInfo, LoginAttempt, UserPasswordHistory 表）
3. ⏭️ 集成到现有 API（添加验证逻辑）
4. ⏭️ 集成到现有审计日志（添加脱敏和增强字段）
5. ⏭️ 配置安全监控告警
