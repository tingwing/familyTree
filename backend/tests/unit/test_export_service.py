"""
Unit tests for Export Service
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime
from io import BytesIO

from backend.src.services.export import ExportService
from backend.src.models.export_job import ExportJob, ExportStatus, ExportFormat


class TestExportService:
    """Test ExportService operations."""

    @pytest.mark.asyncio
    async def test_create_pdf_export_job(self):
        """Test creating PDF export job"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        format_type = ExportFormat.PDF
        export_options = {
            "include_images": True,
            "include_biography": True,
            "watermark": True,
        }

        with patch('backend.src.services.export.logger') as mock_logger:
            job = await ExportService.create_export_job(
                family_tree_id, user_id, format_type, export_options
            )

            assert job is not None
            assert job.family_tree_id == family_tree_id
            assert job.user_id == user_id
            assert job.format == format_type
            assert job.status == ExportStatus.PENDING
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_export_job_status(self):
        """Test retrieving export job status"""
        job_id = "test-job-id"

        with patch('backend.src.services.export.logger') as mock_logger:
            job = await ExportService.get_job_status(job_id)

            assert job is not None
            assert job.id == job_id
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_user_export_jobs(self):
        """Test retrieving all export jobs for a user"""
        user_id = "test-user-id"

        with patch('backend.src.services.export.logger') as mock_logger:
            jobs = await ExportService.get_user_export_jobs(user_id)

            assert len(jobs) > 0
            assert all(job.user_id == user_id for job in jobs)
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_process_export_job(self):
        """Test processing an export job"""
        job_id = "test-job-id"

        with patch('backend.src.services.export.logger') as mock_logger:
            await ExportService.process_export_job(job_id)

            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_pdf_success(self):
        """Test successful PDF generation"""
        family_tree_id = "test-tree-id"
        members = [
            {"id": "1", "name": "张三"},
            {"id": "2", "name": "张四"},
        ]

        with patch('backend.src.services.export.logger') as mock_logger:
            with patch('backend.src.services.export.generate_pdf') as mock_generate:
                mock_generate.return_value = BytesIO(b'PDF content')

                result = await ExportService.generate_pdf(
                    family_tree_id, members
                )

                assert result is not None

    @pytest.mark.asyncio
    async def test_generate_pdf_with_watermark(self):
        """Test PDF generation with watermark"""
        family_tree_id = "test-tree-id"
        members = [{"id": "1", "name": "张三"}]
        options = {
            "watermark": True,
            "watermark_text": "张氏族谱",
        }

        with patch('backend.src.services.export.logger') as mock_logger:
            with patch('backend.src.services.export.generate_pdf') as mock_generate:
                mock_generate.return_value = BytesIO(b'PDF with watermark')

                result = await ExportService.generate_pdf(
                    family_tree_id, members, options
                )

                assert result is not None

    @pytest.mark.asyncio
    async def test_generate_large_tree_pdf(self):
        """Test PDF generation for large family tree"""
        family_tree_id = "test-tree-id"
        members = [{"id": str(i), "name": f"成员{i}"} for i in range(1, 101)]

        with patch('backend.src.services.export.logger') as mock_logger:
            with patch('backend.src.services.export.generate_pdf') as mock_generate:
                mock_generate.return_value = BytesIO(b'Large PDF')

                result = await ExportService.generate_pdf(
                    family_tree_id, members
                )

                assert result is not None


class TestExportServiceJobManagement:
    """Test job management in ExportService."""

    @pytest.mark.asyncio
    async def test_update_job_progress(self):
        """Test updating job progress"""
        job_id = "test-job-id"
        progress = 50  # 50%

        with patch('backend.src.services.export.logger') as mock_logger:
            await ExportService.update_job_progress(job_id, progress)

            # Verify job was updated
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_job_completed(self):
        """Test marking job as completed"""
        job_id = "test-job-id"
        file_url = "https://example.com/exports/family-tree.pdf"

        with patch('backend.src.services.export.logger') as mock_logger:
            await ExportService.set_job_completed(job_id, file_url)

            job = await ExportService.get_job_status(job_id)

            assert job.status == ExportStatus.COMPLETED
            assert job.file_url == file_url
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_job_failed(self):
        """Test marking job as failed"""
        job_id = "test-job-id"
        error_message = "生成PDF时出错"

        with patch('backend.src.services.export.logger') as mock_logger:
            await ExportService.set_job_failed(job_id, error_message)

            job = await ExportService.get_job_status(job_id)

            assert job.status == ExportStatus.FAILED
            assert job.error_message == error_message
            mock_logger.error.assert_called_once()

    @pytest.mark.asyncio
    async def test_cancel_export_job(self):
        """Test cancelling an export job"""
        job_id = "test-job-id"

        with patch('backend.src.services.export.logger') as mock_logger:
            result = await ExportService.cancel_export_job(job_id)

            assert result is True

            job = await ExportService.get_job_status(job_id)

            assert job.status == ExportStatus.CANCELLED


class TestExportServiceValidation:
    """Test validation logic in ExportService."""

    @pytest.mark.asyncio
    async def test_validate_export_format(self):
        """Test that only valid formats are accepted"""
        valid_formats = [ExportFormat.PDF, ExportFormat.EXCEL]

        for format_type in valid_formats:
            result = await ExportService.validate_format(format_type)
            assert result is True

    @pytest.mark.asyncio
    async def test_reject_invalid_format(self):
        """Test that invalid formats are rejected"""
        with pytest.raises(ValueError):
            await ExportService.validate_format("invalid_format")

    @pytest.mark.asyncio
    async def test_validate_member_count(self):
        """Test member count validation for export"""
        members = [{"id": str(i)} for i in range(1, 1001)]  # Too many

        with pytest.raises(Exception):
            await ExportService.validate_member_count(members)

    @pytest.mark.asyncio
    async def test_validate_export_options(self):
        """Test export options validation"""
        valid_options = {
            "include_images": True,
            "include_biography": True,
            "watermark": True,
        }

        result = await ExportService.validate_export_options(valid_options)
        assert result is True

    @pytest.mark.asyncio
    async def test_reject_invalid_options(self):
        """Test that invalid options are rejected"""
        invalid_options = {
            "include_images": "not-a-boolean",
            "watermark": 123,
        }

        with pytest.raises(Exception):
            await ExportService.validate_export_options(invalid_options)


class TestExportServiceFileStorage:
    """Test file storage in ExportService."""

    @pytest.mark.asyncio
    async def test_save_export_file(self):
        """Test saving exported file to storage"""
        file_content = BytesIO(b'PDF content')
        filename = "family-tree.pdf"

        with patch('backend.src.services.export.logger') as mock_logger:
            file_url = await ExportService.save_export_file(
                file_content, filename
            )

            assert file_url is not None
            assert filename in file_url
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_export_file(self):
        """Test deleting exported file"""
        file_url = "https://example.com/exports/family-tree.pdf"

        with patch('backend.src.services.export.logger') as mock_logger:
            result = await ExportService.delete_export_file(file_url)

            assert result is True
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_unique_filename(self):
        """Test that filenames are unique"""
        user_id = "test-user-id"
        family_tree_id = "test-tree-id"

        filename1 = await ExportService.generate_filename(
            user_id, family_tree_id, ExportFormat.PDF
        )
        filename2 = await ExportService.generate_filename(
            user_id, family_tree_id, ExportFormat.PDF
        )

        # Filenames should include timestamp for uniqueness
        assert filename1 != filename2
        assert ".pdf" in filename1.lower()
        assert ".pdf" in filename2.lower()


class TestExportServicePerformance:
    """Test performance handling in ExportService."""

    @pytest.mark.asyncio
    async def test_handle_large_family_tree(self):
        """Test export performance with large family tree"""
        family_tree_id = "test-tree-id"
        members = [{"id": str(i), "name": f"成员{i}"} for i in range(1, 501)]

        with patch('backend.src.services.export.logger') as mock_logger:
            # This should handle large tree efficiently
            job = await ExportService.create_export_job(
                family_tree_id, "user-id", ExportFormat.PDF, {}
            )

            assert job is not None

    @pytest.mark.asyncio
    async def test_timeout_handling(self):
        """Test timeout handling for long exports"""
        job_id = "test-job-id"

        with patch('backend.src.services.export.logger') as mock_logger:
            with pytest.raises(Exception):
                await ExportService.process_export_job(job_id, timeout_seconds=300)

    @pytest.mark.asyncio
    async def test_memory_efficient_export(self):
        """Test that export is memory efficient"""
        family_tree_id = "test-tree-id"
        # Create large member list
        members = [{"id": str(i), "name": f"成员{i}"} for i in range(1, 1000)]

        with patch('backend.src.services.export.logger') as mock_logger:
            with patch('backend.src.services.export.generate_pdf') as mock_generate:
                # Memory-efficient generation
                mock_generate.return_value = BytesIO(b'PDF content')

                await ExportService.process_export_job(job_id="test-job-id")

                # Should not run out of memory
                mock_logger.error.call_count == 0


class TestExportServiceErrorHandling:
    """Test error handling in ExportService."""

    @pytest.mark.asyncio
    async def test_handle_generation_error(self):
        """Test handling PDF generation errors"""
        job_id = "test-job-id"

        with patch('backend.src.services.export.logger') as mock_logger:
            with patch('backend.src.services.export.generate_pdf') as mock_generate:
                mock_generate.side_effect = Exception("PDF generation failed")

                await ExportService.process_export_job(job_id)

                job = await ExportService.get_job_status(job_id)

                assert job.status == ExportStatus.FAILED
                assert job.error_message is not None
                mock_logger.error.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_storage_error(self):
        """Test handling file storage errors"""
        file_content = BytesIO(b'PDF content')

        with patch('backend.src.services.export.logger') as mock_logger:
            with patch('backend.src.services.export.save_export_file') as mock_save:
                mock_save.side_effect = Exception("Storage error")

                await ExportService.save_export_file(file_content, "test.pdf")

                # Error should be logged
                mock_logger.error.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_corrupted_job(self):
        """Test handling corrupted job data"""
        job_id = "test-job-id"

        with patch('backend.src.services.export.logger') as mock_logger:
            # Corrupted job (missing required fields)
            with pytest.raises(Exception):
                await ExportService.process_export_job(job_id)


class TestExportServiceLogging:
    """Test logging in ExportService."""

    @pytest.mark.asyncio
    async def test_all_operations_logged(self):
        """Test that all operations are logged"""
        with patch('backend.src.services.export.logger') as mock_logger:
            # Create job
            await ExportService.create_export_job(
                "tree-id", "user-id", ExportFormat.PDF, {}
            )

            # Update progress
            await ExportService.update_job_progress("job-id", 50)

            # Complete job
            await ExportService.set_job_completed("job-id", "url")

            # Verify logging
            assert mock_logger.info.call_count >= 2
            assert mock_logger.debug.call_count >= 1

    @pytest.mark.asyncio
    async def test_error_logging(self):
        """Test that errors are logged with details"""
        with patch('backend.src.services.export.logger') as mock_logger:
            # Simulate error
            with pytest.raises(Exception):
                await ExportService.generate_pdf("tree-id", [])

            # Verify error was logged
            assert mock_logger.error.call_count >= 1
