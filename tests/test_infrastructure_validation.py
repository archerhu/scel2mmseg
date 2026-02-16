import pytest
import sys
import os
from pathlib import Path


class TestInfrastructureValidation:
    """Validation tests to ensure the testing infrastructure is properly set up."""
    
    def test_pytest_is_available(self):
        """Verify pytest is installed and available."""
        assert pytest.__version__
    
    def test_project_root_in_path(self):
        """Verify the project root is in the Python path."""
        project_root = Path(__file__).parent.parent
        assert str(project_root) in sys.path or str(project_root.absolute()) in sys.path
    
    def test_can_import_main_module(self):
        """Verify we can import the main module (skip if Python 2 syntax)."""
        try:
            import scel2mmseg
            assert hasattr(scel2mmseg, 'get_word_from_sogou_cell_dict')
            assert hasattr(scel2mmseg, 'main')
        except SyntaxError:
            pytest.skip("Main module has Python 2 syntax, skipping import test")
    
    def test_temp_dir_fixture(self, temp_dir):
        """Verify temp_dir fixture works correctly."""
        assert temp_dir.exists()
        assert temp_dir.is_dir()
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")
        assert test_file.exists()
        assert test_file.read_text() == "test content"
    
    def test_temp_file_fixture(self, temp_file):
        """Verify temp_file fixture works correctly."""
        assert temp_file.exists()
        assert temp_file.is_file()
        temp_file.write_text("test data")
        assert temp_file.read_text() == "test data"
    
    def test_mock_config_fixture(self, mock_config):
        """Verify mock_config fixture provides expected structure."""
        assert isinstance(mock_config, dict)
        assert "input_encoding" in mock_config
        assert "output_encoding" in mock_config
        assert mock_config["input_encoding"] == "UTF-16LE"
        assert mock_config["output_encoding"] == "UTF-8"
    
    def test_sample_text_data_fixture(self, sample_text_data):
        """Verify sample_text_data fixture provides test data."""
        assert isinstance(sample_text_data, dict)
        assert "pinyin" in sample_text_data
        assert "chinese" in sample_text_data
        assert sample_text_data["chinese"] == "中文"
    
    @pytest.mark.unit
    def test_unit_marker(self):
        """Verify unit test marker works."""
        assert True
    
    @pytest.mark.integration
    def test_integration_marker(self):
        """Verify integration test marker works."""
        assert True
    
    @pytest.mark.slow
    def test_slow_marker(self):
        """Verify slow test marker works."""
        import time
        time.sleep(0.1)
        assert True
    
    def test_capture_stdout_fixture(self, capture_stdout, capsys):
        """Verify capture_stdout fixture works correctly."""
        print("Test output")
        captured = capsys.readouterr()
        assert "Test output" in captured.out
    
    def test_cleanup_files_fixture(self, cleanup_files, temp_dir):
        """Verify cleanup_files fixture works correctly."""
        test_file = temp_dir / "cleanup_test.txt"
        test_file.write_text("test")
        cleanup_files(test_file)
        assert test_file.exists()
    
    def test_output_file_fixture(self, output_file):
        """Verify output_file fixture provides a path."""
        assert isinstance(output_file, Path)
        assert output_file.name == "output.txt"
        assert not output_file.exists()
    
    def test_sample_binary_file_fixture(self, sample_binary_file):
        """Verify sample_binary_file fixture creates a binary file."""
        assert sample_binary_file.exists()
        with open(sample_binary_file, 'rb') as f:
            content = f.read()
        assert content == b'\x00\x01\x02\x03\x04\x05'
    
    def test_mock_scel_file_fixture(self, mock_scel_file):
        """Verify mock_scel_file fixture creates a mock .scel file."""
        assert mock_scel_file.exists()
        assert mock_scel_file.suffix == ".scel"
        assert mock_scel_file.stat().st_size > 0x1540
    
    def test_test_resources_dir_fixture(self, test_resources_dir):
        """Verify test_resources_dir fixture provides a directory."""
        assert test_resources_dir.exists()
        assert test_resources_dir.is_dir()
        assert test_resources_dir.name == "resources"


class TestCoverageConfiguration:
    """Tests to validate coverage configuration."""
    
    def test_coverage_configured(self):
        """Verify coverage is properly configured."""
        import coverage
        assert coverage.__version__
    
    def test_pyproject_toml_exists(self):
        """Verify pyproject.toml exists with proper configuration."""
        project_root = Path(__file__).parent.parent
        pyproject_path = project_root / "pyproject.toml"
        assert pyproject_path.exists()
        
        content = pyproject_path.read_text()
        assert "[tool.pytest.ini_options]" in content
        assert "[tool.coverage.run]" in content
        assert "[tool.coverage.report]" in content
        assert "pytest-cov" in content