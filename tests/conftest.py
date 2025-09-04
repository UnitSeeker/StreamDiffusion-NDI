"""
Shared pytest fixtures for testing infrastructure.

This module contains common fixtures that can be used across all test modules.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, MagicMock
import json
import os


@pytest.fixture
def temp_dir():
    """
    Create a temporary directory for testing.
    
    Yields:
        Path: Temporary directory path that is cleaned up after test.
    """
    temp_path = Path(tempfile.mkdtemp())
    try:
        yield temp_path
    finally:
        shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def temp_file(temp_dir):
    """
    Create a temporary file in a temporary directory.
    
    Args:
        temp_dir: Temporary directory fixture
        
    Yields:
        Path: Temporary file path
    """
    temp_file_path = temp_dir / "test_file.txt"
    temp_file_path.touch()
    yield temp_file_path


@pytest.fixture
def sample_config():
    """
    Sample configuration dictionary for testing.
    
    Returns:
        dict: Sample configuration data
    """
    return {
        "server_name": "test_server",
        "port": 5555,
        "width": 512,
        "height": 512,
        "fps": 30,
        "acceleration": "xformers",
        "use_denoising_batch": True,
        "cfg_type": "none",
        "seed": 2,
        "delta": 1.0,
        "do_add_noise": True,
        "frame_buffer_size": 1,
        "warmup": 10,
        "safety_checker": False
    }


@pytest.fixture
def mock_config_file(temp_dir, sample_config):
    """
    Create a mock configuration file.
    
    Args:
        temp_dir: Temporary directory fixture
        sample_config: Sample configuration fixture
        
    Yields:
        Path: Path to mock config file
    """
    config_file = temp_dir / "config.json"
    with open(config_file, 'w') as f:
        json.dump(sample_config, f)
    yield config_file


@pytest.fixture
def mock_opencv():
    """
    Mock OpenCV cv2 module.
    
    Returns:
        Mock: Mocked cv2 module
    """
    mock_cv2 = Mock()
    mock_cv2.VideoCapture.return_value = Mock()
    mock_cv2.CAP_PROP_FRAME_WIDTH = 3
    mock_cv2.CAP_PROP_FRAME_HEIGHT = 4
    mock_cv2.CAP_PROP_FPS = 5
    mock_cv2.COLOR_BGR2RGB = 4
    mock_cv2.cvtColor.return_value = Mock()
    return mock_cv2


@pytest.fixture
def mock_ndi():
    """
    Mock NDI-python module.
    
    Returns:
        Mock: Mocked NDI module with common methods
    """
    mock_ndi = Mock()
    
    # Mock NDI structures
    mock_ndi.VideoFrameV2 = Mock()
    mock_ndi.VideoFrameV2.return_value = Mock()
    
    mock_ndi.SendCreate = Mock()
    mock_ndi.SendCreate.return_value = Mock()
    
    mock_ndi.find_create_default_sources = Mock()
    mock_ndi.find_create_default_sources.return_value = Mock()
    
    mock_ndi.find_get_current_sources = Mock()
    mock_ndi.find_get_current_sources.return_value = []
    
    return mock_ndi


@pytest.fixture
def mock_osc_client():
    """
    Mock OSC client for testing.
    
    Returns:
        Mock: Mocked OSC client
    """
    mock_client = Mock()
    mock_client.send_message = Mock()
    return mock_client


@pytest.fixture
def sample_image_array():
    """
    Create a sample numpy array representing an image.
    
    Returns:
        Mock: Mock numpy array with shape attribute
    """
    import numpy as np
    # Create a simple 3-channel RGB image (height=100, width=100, channels=3)
    return np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)


@pytest.fixture
def mock_environment_vars():
    """
    Mock environment variables for testing.
    
    Yields:
        dict: Dictionary of environment variables that were set
    """
    original_env = os.environ.copy()
    test_env_vars = {
        "TEST_MODE": "1",
        "DEBUG": "0"
    }
    
    # Set test environment variables
    for key, value in test_env_vars.items():
        os.environ[key] = value
    
    try:
        yield test_env_vars
    finally:
        # Restore original environment
        os.environ.clear()
        os.environ.update(original_env)


@pytest.fixture
def capture_logs(caplog):
    """
    Fixture to capture and provide access to logs during testing.
    
    Args:
        caplog: pytest's built-in log capture fixture
        
    Returns:
        caplog: The caplog fixture for log assertions
    """
    return caplog


@pytest.fixture(scope="session")
def test_data_dir():
    """
    Provide path to test data directory.
    
    Returns:
        Path: Path to test data directory
    """
    return Path(__file__).parent / "data"


@pytest.fixture
def mock_stream_diffusion():
    """
    Mock StreamDiffusion related components.
    
    Returns:
        Mock: Mock object for StreamDiffusion components
    """
    mock_sd = Mock()
    mock_sd.prepare = Mock()
    mock_sd.stream = Mock()
    mock_sd.stream.return_value = Mock()  # Mock generated image
    return mock_sd


# Markers for different test types
pytest_plugins = []


def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line("markers", "unit: mark test as a unit test")
    config.addinivalue_line("markers", "integration: mark test as an integration test") 
    config.addinivalue_line("markers", "slow: mark test as slow running")


# Fixture for test isolation
@pytest.fixture(autouse=True)
def isolate_tests(monkeypatch):
    """
    Automatically isolate each test by clearing imports and mocking system calls.
    
    This fixture runs automatically for every test to ensure isolation.
    """
    # Clear any cached modules that might interfere with testing
    modules_to_clear = []
    for module_name in list(sys.modules.keys()):
        if any(name in module_name for name in ['sd_ndi', 'test_']):
            modules_to_clear.append(module_name)
    
    for module_name in modules_to_clear:
        if module_name in sys.modules:
            del sys.modules[module_name]


import sys