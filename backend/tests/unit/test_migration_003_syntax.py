"""Syntax validation tests for migration 003."""

import ast
import importlib.util
from pathlib import Path


def test_migration_003_syntax():
    """Test that migration 003 has valid Python syntax."""
    migration_path = Path(__file__).parent.parent.parent / "alembic" / "versions" / "20260310_1500_003_add_image_preferences.py"
    
    with open(migration_path, "r") as f:
        code = f.read()
    
    # This will raise SyntaxError if the code is invalid
    ast.parse(code)
    
    # If we get here, syntax is valid
    assert True


def test_migration_003_has_required_functions():
    """Test that migration 003 has upgrade and downgrade functions."""
    migration_path = Path(__file__).parent.parent.parent / "alembic" / "versions" / "20260310_1500_003_add_image_preferences.py"
    
    with open(migration_path, "r") as f:
        code = f.read()
    
    tree = ast.parse(code)
    
    # Find all function definitions
    functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    
    assert "upgrade" in functions, "Migration must have upgrade() function"
    assert "downgrade" in functions, "Migration must have downgrade() function"


def test_migration_003_has_correct_revision_ids():
    """Test that migration 003 has correct revision identifiers."""
    migration_path = Path(__file__).parent.parent.parent / "alembic" / "versions" / "20260310_1500_003_add_image_preferences.py"
    
    with open(migration_path, "r") as f:
        content = f.read()
    
    # Check revision IDs
    assert "revision: str = '003'" in content, "Migration must have revision = '003'"
    assert "down_revision: Union[str, None] = '002'" in content, "Migration must revise '002'"


def test_migration_003_imports():
    """Test that migration 003 has required imports."""
    migration_path = Path(__file__).parent.parent.parent / "alembic" / "versions" / "20260310_1500_003_add_image_preferences.py"
    
    with open(migration_path, "r") as f:
        content = f.read()
    
    # Check required imports
    assert "from alembic import op" in content, "Must import op from alembic"
    assert "import sqlalchemy as sa" in content, "Must import sqlalchemy"
    assert "from sqlalchemy.dialects.postgresql import JSONB" in content, "Must import JSONB for PostgreSQL"


def test_migration_003_operations():
    """Test that migration 003 contains expected operations."""
    migration_path = Path(__file__).parent.parent.parent / "alembic" / "versions" / "20260310_1500_003_add_image_preferences.py"
    
    with open(migration_path, "r") as f:
        content = f.read()
    
    # Check upgrade operations
    assert "op.add_column" in content, "Upgrade must use op.add_column"
    assert "'user_configs'" in content, "Must modify user_configs table"
    assert "'image_preferences'" in content, "Must add image_preferences column"
    assert "'character_profiles'" in content, "Must add character_profiles column"
    assert "JSONB" in content, "Must use JSONB type"
    
    # Check downgrade operations
    assert "op.drop_column" in content, "Downgrade must use op.drop_column"
