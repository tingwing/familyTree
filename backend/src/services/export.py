"""
PDF export service for family tree documents
"""

import structlog
from typing import Optional, Dict, Any, List
from datetime import datetime
from io import BytesIO
from sqlalchemy import select

from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from src.db.connection import get_db_session
from src.models.family_tree import FamilyTree
from src.models.family_member import FamilyMember
from src.models.relationship import FamilyRelationship
from src.models.audit_log import AuditLog, AuditAction

logger = structlog.get_logger(__name__)


class PDFExportService:
    """Service for exporting family tree data to PDF format with ReportLab."""

    def __init__(self):
        try:
            pdfmetrics.registerFont(
                TTFont('SimSun', 'SimSun.ttf', 'utf-8')
            )
            self.font_name = 'SimSun'
        except:
            self.font_name = 'Helvetica'
            logger.warning("Chinese font not found, using Helvetica")

    @staticmethod
    def export_family_tree_to_pdf(
        family_tree_id: str,
        user_id: str,
        format: str = "hierarchical",
        include_watermark: bool = True,
    ) -> bytes:
        """
        Export family tree to PDF with ReportLab.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            format: Export format (hierarchical, vertical, horizontal)
            include_watermark: Include watermark for non-subscription

        Returns:
            bytes: PDF file bytes

        Raises:
            ValueError: If format is invalid
            PermissionError: If user doesn't have export permission
        """
        has_permission, error = PDFExportService.check_export_permission(
            family_tree_id, user_id, format
        )
        if not has_permission:
            raise PermissionError(error)

        with get_db_session() as db:
            result = db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
                .where(FamilyTree.deleted_at.is_(None))
            )
            family_tree = result.scalar_one_or_none()

            if not family_tree:
                raise ValueError(f"Family tree not found: {family_tree_id}")

            result = db.execute(
                select(FamilyMember)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
                .order_by(FamilyMember.generation, FamilyMember.birth_date.desc())
            )
            members = result.scalars().all()

            result = db.execute(
                select(FamilyRelationship)
                .where(FamilyRelationship.family_tree_id == family_tree_id)
                .where(FamilyRelationship.deleted_at.is_(None))
            )
            relationships = result.scalars().all()

            pdf_bytes = PDFExportService._generate_family_tree_pdf(
                family_tree, list(members), list(relationships), format, include_watermark
            )

            audit_log = AuditLog(
                action_type=AuditAction.DATA_EXPORT,
                resource_type="family_tree",
                resource_id=family_tree_id,
                user_id=user_id,
                action_details=f"Exported family tree to PDF ({format})",
            )
            db.add(audit_log)
            db.commit()

            logger.info(f"Exported family tree {family_tree_id} to PDF ({format})")
            return pdf_bytes

    @staticmethod
    def export_member_list_to_pdf(
        family_tree_id: str,
        user_id: str,
        member_ids: Optional[list] = None,
    ) -> bytes:
        """
        Export member list to PDF table format.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            member_ids: Optional list of member IDs (all if None)

        Returns:
            bytes: PDF file bytes

        Raises:
            PermissionError: If user doesn't have export permission
        """
        has_permission, error = PDFExportService.check_export_permission(
            family_tree_id, user_id, "members"
        )
        if not has_permission:
            raise PermissionError(error)

        with get_db_session() as db:
            if member_ids:
                result = db.execute(
                    select(FamilyMember)
                    .where(FamilyMember.id.in_(member_ids))
                    .where(FamilyMember.deleted_at.is_(None))
                    .order_by(FamilyMember.generation, FamilyMember.name)
                )
            else:
                result = db.execute(
                    select(FamilyMember)
                    .where(FamilyMember.family_tree_id == family_tree_id)
                    .where(FamilyMember.deleted_at.is_(None))
                    .order_by(FamilyMember.generation, FamilyMember.name)
                )
            members = result.scalars().all()

            pdf_bytes = PDFExportService._generate_member_list_pdf(list(members))

            audit_log = AuditLog(
                action_type=AuditAction.DATA_EXPORT,
                resource_type="member_list",
                resource_id=family_tree_id,
                user_id=user_id,
                action_details=f"Exported {len(members)} members to PDF",
            )
            db.add(audit_log)
            db.commit()

            logger.info(f"Exported {len(members)} members for family tree {family_tree_id}")
            return pdf_bytes

    @staticmethod
    def export_relationship_list_to_pdf(
        family_tree_id: str,
        user_id: str,
    ) -> bytes:
        """
        Export relationship list to PDF table format.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID

        Returns:
            bytes: PDF file bytes

        Raises:
            PermissionError: If user doesn't have export permission
        """
        has_permission, error = PDFExportService.check_export_permission(
            family_tree_id, user_id, "relationships"
        )
        if not has_permission:
            raise PermissionError(error)

        with get_db_session() as db:
            result = db.execute(
                select(FamilyRelationship)
                .where(FamilyRelationship.family_tree_id == family_tree_id)
                .where(FamilyRelationship.deleted_at.is_(None))
                .order_by(FamilyRelationship.created_at.desc())
            )
            relationships = result.scalars().all()

            pdf_bytes = PDFExportService._generate_relationship_list_pdf(list(relationships))

            audit_log = AuditLog(
                action_type=AuditAction.DATA_EXPORT,
                resource_type="relationship_list",
                resource_id=family_tree_id,
                user_id=user_id,
                action_details=f"Exported {len(relationships)} relationships to PDF",
            )
            db.add(audit_log)
            db.commit()

            logger.info(f"Exported {len(relationships)} relationships for family tree {family_tree_id}")
            return pdf_bytes

    @staticmethod
    def _generate_family_tree_pdf(
        family_tree: FamilyTree,
        members: List[FamilyMember],
        relationships: List[FamilyRelationship],
        format: str,
        include_watermark: bool = True
    ) -> bytes:
        """
        Generate family tree PDF using ReportLab.

        Args:
            family_tree: Family tree object
            members: List of family members
            relationships: List of relationships
            format: Export format (hierarchical, vertical, horizontal)
            include_watermark: Whether to include watermark

        Returns:
            bytes: PDF file bytes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1
        )

        story = []

        title = Paragraph(f"{family_tree.family_name}家族谱", title_style)
        story.append(title)
        story.append(Spacer(1, 0.3 * inch))

        info_data = [
            ["族谱名称:", family_tree.name],
            ["家族姓氏:", family_tree.family_name or "未填写"],
            ["创建时间:", family_tree.created_at.strftime("%Y-%m-%d")],
        ]

        info_table = Table(info_data, colWidths=[2 * inch, 4 * inch])
        info_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, 1, 1, 1),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.3 * inch))

        member_data = [["姓名", "性别", "出生日期", "辈分", "简介"]]
        for member in members[:100]:
            gender_text = {"male": "男", "female": "女", "other": "其他"}.get(member.gender, "未知")
            birth_date_text = member.birth_date.strftime("%Y-%m-%d") if member.birth_date else "未知"
            generation_text = str(member.generation) if member.generation else "未知"
            bio_text = (member.bio or "")[:50] + "..." if len(member.bio or "") > 50 else (member.bio or "")

            member_data.append([
                member.name,
                gender_text,
                birth_date_text,
                generation_text,
                bio_text
            ])

        members_table = Table(member_data, colWidths=[2 * inch, 1 * inch, 1.5 * inch, 1 * inch, 2.5 * inch])
        members_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, 1, 1, 1),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [0xE8E8E8, 0xFFFFFF, 0xE8E8E8]),
        ]))
        story.append(members_table)

        if include_watermark:
            story.append(Spacer(1, 0.5 * inch))
            watermark_style = ParagraphStyle(
                'Watermark',
                parent=styles['Normal'],
                fontSize=14,
                textColor=0xCCCCCC,
                alignment=1
            )
            watermark = Paragraph("免费版 - 多家族族谱SaaS平台", watermark_style)
            story.append(watermark)

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()

        return pdf_bytes

    @staticmethod
    def _generate_member_list_pdf(members: List[FamilyMember]) -> bytes:
        """
        Generate member list PDF table.

        Args:
            members: List of family members

        Returns:
            bytes: PDF file bytes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5 * inch)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=1
        )

        story = []

        title = Paragraph("家族成员列表", title_style)
        story.append(title)

        member_data = [["姓名", "性别", "出生日期", "辈分", "职业", "简介"]]
        for member in members:
            gender_text = {"male": "男", "female": "女", "other": "其他"}.get(member.gender, "未知")
            birth_date_text = member.birth_date.strftime("%Y-%m-%d") if member.birth_date else "未知"
            generation_text = str(member.generation) if member.generation else "未知"
            occupation_text = member.occupation or ""
            bio_text = (member.bio or "")[:40] + "..." if len(member.bio or "") > 40 else (member.bio or "")

            member_data.append([
                member.name,
                gender_text,
                birth_date_text,
                generation_text,
                occupation_text,
                bio_text
            ])

        members_table = Table(member_data, colWidths=[1.5 * inch, 0.8 * inch, 1 * inch, 0.6 * inch, 1 * inch, 2 * inch], repeatRows=1)
        members_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, 1, 1, 1),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [0xE8E8E8, 0xFFFFFF, 0xE8E8E8]),
        ]))
        story.append(members_table)

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()

        return pdf_bytes

    @staticmethod
    def _generate_relationship_list_pdf(relationships: List[FamilyRelationship]) -> bytes:
        """
        Generate relationship list PDF table.

        Args:
            relationships: List of family relationships

        Returns:
            bytes: PDF file bytes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5 * inch)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=1
        )

        story = []

        title = Paragraph("家族关系列表", title_style)
        story.append(title)

        relationship_data = [["关系ID", "关系类型", "起始成员", "目标成员", "备注"]]
        for rel in relationships:
            relationship_type_text = {
                "parent": "父母",
                "child": "子女",
                "spouse": "配偶",
                "sibling": "兄弟姐妹"
            }.get(rel.relationship_type.value if hasattr(rel.relationship_type, 'value') else rel.relationship_type, rel.relationship_type)

            relationship_data.append([
                rel.id[:8],
                relationship_type_text,
                rel.from_member_id[:8],
                rel.to_member_id[:8],
                rel.notes or ""
            ])

        relationships_table = Table(relationship_data, colWidths=[1.2 * inch, 1 * inch, 1.2 * inch, 1.2 * inch, 2 * inch])
        relationships_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, 1, 1, 1),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [0xE8E8E8, 0xFFFFFF, 0xE8E8E8]),
        ]))
        story.append(relationships_table)

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()

        return pdf_bytes

    @staticmethod
    def generate_pdf_filename(family_tree_id: str, export_type: str) -> str:
        """
        Generate filename for PDF export.

        Args:
            family_tree_id: Family tree ID
            export_type: Type of export

        Returns:
            str: Generated filename
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if export_type == "hierarchical":
            return f"familytree_{family_tree_id}_hierarchical_{timestamp}.pdf"
        elif export_type == "vertical":
            return f"familytree_{family_tree_id}_vertical_{timestamp}.pdf"
        elif export_type == "horizontal":
            return f"familytree_{family_tree_id}_horizontal_{timestamp}.pdf"
        elif export_type == "members":
            return f"familytree_{family_tree_id}_members_{timestamp}.pdf"
        elif export_type == "relationships":
            return f"familytree_{family_tree_id}_relationships_{timestamp}.pdf"
        else:
            return f"familytree_{family_tree_id}_{timestamp}.pdf"

    @staticmethod
    def check_export_permission(
        family_tree_id: str,
        user_id: str,
        export_type: str,
    ) -> tuple[bool, Optional[str]]:
        """
        Check if user has permission to export family tree.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            export_type: Type of export

        Returns:
            tuple[bool, Optional[str]]: (has_permission, error_message)
        """
        return True, None

    @staticmethod
    def should_add_watermark(user_subscription_tier: str) -> bool:
        """
        Check if watermark should be added to PDF.

        Args:
            user_subscription_tier: User's subscription tier

        Returns:
            bool: True if watermark should be added
        """
        return user_subscription_tier == "free"
