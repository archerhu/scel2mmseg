import os
import sys
import tempfile
import shutil
from pathlib import Path
from typing import Generator, Dict, Any
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for testing."""
    temp_path = Path(tempfile.mkdtemp())
    try:
        yield temp_path
    finally:
        if temp_path.exists():
            shutil.rmtree(temp_path)


@pytest.fixture
def temp_file(temp_dir: Path) -> Generator[Path, None, None]:
    """Create a temporary file for testing."""
    temp_file_path = temp_dir / "test_file.txt"
    temp_file_path.touch()
    yield temp_file_path


@pytest.fixture
def sample_binary_file(temp_dir: Path) -> Generator[Path, None, None]:
    """Create a sample binary file for testing."""
    binary_file = temp_dir / "sample.bin"
    with open(binary_file, 'wb') as f:
        f.write(b'\x00\x01\x02\x03\x04\x05')
    yield binary_file


@pytest.fixture
def mock_scel_file(temp_dir: Path) -> Generator[Path, None, None]:
    """Create a mock .scel file for testing."""
    scel_file = temp_dir / "test.scel"
    with open(scel_file, 'wb') as f:
        header = b'\x00' * 128
        header = header[:4] + b'\x44' + header[5:]
        f.write(header)
        f.write(b'\x00' * 0x1540)
        f.write(b'\x00\x00\x00\x00')
        py_data = b'\x7a\x75\x6f\x00\x06\x00z\x00u\x00o\x00'
        f.write(py_data)
    yield scel_file


@pytest.fixture
def output_file(temp_dir: Path) -> Generator[Path, None, None]:
    """Create a path for output file testing."""
    output_path = temp_dir / "output.txt"
    yield output_path


@pytest.fixture
def mock_config() -> Dict[str, Any]:
    """Provide mock configuration for testing."""
    return {
        "input_encoding": "UTF-16LE",
        "output_encoding": "UTF-8",
        "buffer_size": 1024,
        "debug": False
    }


@pytest.fixture
def sample_text_data() -> Dict[str, str]:
    """Provide sample text data for testing."""
    return {
        "pinyin": "zhong'wen",
        "chinese": "中文",
        "english": "Chinese",
        "mixed": "中文English123"
    }


@pytest.fixture(autouse=True)
def reset_sys_argv():
    """Reset sys.argv before each test."""
    original_argv = sys.argv.copy()
    yield
    sys.argv = original_argv


@pytest.fixture
def mock_file_system(monkeypatch, temp_dir: Path):
    """Mock file system operations."""
    def mock_exists(path):
        return Path(path).name in os.listdir(temp_dir)
    
    def mock_isdir(path):
        full_path = temp_dir / Path(path).name
        return full_path.is_dir()
    
    def mock_isfile(path):
        full_path = temp_dir / Path(path).name
        return full_path.is_file()
    
    monkeypatch.setattr(os.path, "exists", mock_exists)
    monkeypatch.setattr(os.path, "isdir", mock_isdir)
    monkeypatch.setattr(os.path, "isfile", mock_isfile)
    
    return temp_dir


@pytest.fixture
def capture_stdout(monkeypatch):
    """Capture stdout for testing print statements."""
    import io
    captured_output = io.StringIO()
    monkeypatch.setattr('sys.stdout', captured_output)
    return captured_output


@pytest.fixture(scope="session")
def test_resources_dir() -> Path:
    """Get the path to test resources directory."""
    resources_path = Path(__file__).parent / "resources"
    resources_path.mkdir(exist_ok=True)
    return resources_path


@pytest.fixture
def cleanup_files():
    """Cleanup files created during testing."""
    files_to_cleanup = []
    
    def add_file(filepath):
        files_to_cleanup.append(filepath)
    
    yield add_file
    
    for filepath in files_to_cleanup:
        if Path(filepath).exists():
            if Path(filepath).is_file():
                Path(filepath).unlink()
            elif Path(filepath).is_dir():
                shutil.rmtree(filepath)