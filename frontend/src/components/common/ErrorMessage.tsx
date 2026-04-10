import React from "react";
import { Alert, Button, Space } from "antd";
import { CloseCircleOutlined, ReloadOutlined } from "@ant-design/icons";
import { ApiError, getErrorMessage } from "../../utils/errorHandler";

interface ErrorMessageProps {
  error: ApiError | string | null;
  onRetry?: () => void;
  onDismiss?: () => void;
  closable?: boolean;
}

const ErrorMessage: React.FC<ErrorMessageProps> = ({
  error,
  onRetry,
  onDismiss,
  closable = true,
}) => {
  if (!error) {
    return null;
  }

  const errorMessage = typeof error === "string" ? error : getErrorMessage(error);

  return (
    <Alert
      message={errorMessage}
      type="error"
      showIcon
      closable={closable}
      onClose={onDismiss}
      action={
        onRetry && (
          <Button
            type="link"
            size="small"
            icon={<ReloadOutlined />}
            onClick={onRetry}
          >
            Retry
          </Button>
        )
      }
      icon={<CloseCircleOutlined />}
    />
  );
};

export default ErrorMessage;
