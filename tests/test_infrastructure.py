"""
Infrastructure validation tests.

These tests verify that the testing infrastructure is properly set up and working.
"""

import pytest
import sys
from pathlib import Path


class TestInfrastructure:
    """Test class to validate testing infrastructure setup."""
    
    def test_pytest_working(self):
        """Test that pytest is working correctly."""
        assert True
    
    def test_pytest_markers(self, pytestconfig):
        """Test that custom markers are properly configured."""
        # Get the defined markers from pytest configuration
        defined_markers = pytestconfig.getini("markers")
        marker_names = [marker.split(':')[0] for marker in defined_markers]
        
        # Check that our custom markers are available
        assert 'unit' in marker_names
        assert 'integration' in marker_names
        assert 'slow' in marker_names
    
    @pytest.mark.unit
    def test_unit_marker(self):
        """Test that unit marker works."""
        assert True
    
    @pytest.mark.integration
    def test_integration_marker(self):
        """Test that integration marker works."""
        assert True
    
    @pytest.mark.slow
    def test_slow_marker(self):
        """Test that slow marker works."""
        assert True
    
    def test_fixtures_available(self, temp_dir, sample_config):
        """Test that shared fixtures are working."""
        # Test temp_dir fixture
        assert temp_dir.exists()
        assert temp_dir.is_dir()
        
        # Test sample_config fixture
        assert isinstance(sample_config, dict)
        assert 'server_name' in sample_config
        assert 'port' in sample_config
    
    def test_mock_fixtures(self, mock_opencv, mock_ndi, mock_osc_client):
        """Test that mock fixtures are properly configured."""
        # Test mock_opencv
        assert mock_opencv is not None
        assert hasattr(mock_opencv, 'VideoCapture')
        
        # Test mock_ndi
        assert mock_ndi is not None
        assert hasattr(mock_ndi, 'VideoFrameV2')
        
        # Test mock_osc_client
        assert mock_osc_client is not None
        assert hasattr(mock_osc_client, 'send_message')
    
    def test_test_directory_structure(self):
        """Test that test directory structure exists."""
        project_root = Path(__file__).parent.parent
        tests_dir = project_root / 'tests'
        
        assert tests_dir.exists()
        assert (tests_dir / '__init__.py').exists()
        assert (tests_dir / 'unit').exists()
        assert (tests_dir / 'unit' / '__init__.py').exists()
        assert (tests_dir / 'integration').exists()
        assert (tests_dir / 'integration' / '__init__.py').exists()
        assert (tests_dir / 'conftest.py').exists()
    
    def test_python_path(self):
        """Test that Python path includes project directory."""
        project_root = Path(__file__).parent.parent
        assert str(project_root) in sys.path or any(
            str(project_root) in p for p in sys.path
        )
    
    def test_config_file_fixture(self, mock_config_file, sample_config):
        """Test that config file fixture creates proper file."""
        import json
        
        assert mock_config_file.exists()
        with open(mock_config_file) as f:
            loaded_config = json.load(f)
        assert loaded_config == sample_config
    
    def test_environment_isolation(self, mock_environment_vars):
        """Test that environment variable mocking works."""
        import os
        assert os.environ.get('TEST_MODE') == '1'
        assert 'TEST_MODE' in mock_environment_vars


class TestCoverageSetup:
    """Test coverage configuration."""
    
    def test_coverage_config_exists(self):
        """Test that coverage configuration exists in pyproject.toml."""
        project_root = Path(__file__).parent.parent
        pyproject_file = project_root / 'pyproject.toml'
        
        assert pyproject_file.exists()
        
        content = pyproject_file.read_text()
        assert '[tool.coverage.run]' in content
        assert '[tool.coverage.report]' in content
        assert 'source = ["."]' in content


def test_simple_assertion():
    """Simple test to verify basic pytest functionality."""
    assert 1 + 1 == 2


def test_imports_available():
    """Test that required testing modules can be imported."""
    try:
        import pytest
        import pytest_mock  # This should be available after installation
        assert True
    except ImportError as e:
        pytest.fail(f"Required testing module not available: {e}")


@pytest.mark.parametrize("value,expected", [
    (1, 1),
    (2, 2),
    ("test", "test"),
    ([1, 2, 3], [1, 2, 3])
])
def test_parametrize_working(value, expected):
    """Test that pytest parametrize decorator works."""
    assert value == expected