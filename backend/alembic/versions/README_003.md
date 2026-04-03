# Migration 003: Add Image Preferences to User Configs

## Overview
This migration adds two JSONB columns to the `user_configs` table to support the intelligent image selection feature:
- `image_preferences`: Stores user preferences for image selection (UserImagePreferences schema)
- `character_profiles`: Stores character profiles for consistent AI image generation (CharacterProfile schema)

## Migration Details

**File**: `20260310_1500_003_add_image_preferences.py`
**Revision**: 003
**Revises**: 002
**Created**: 2026-03-10 15:00:00

## Changes

### Upgrade
Adds two new columns to `user_configs` table:
1. `image_preferences` (JSONB, nullable, default: `{}`)
2. `character_profiles` (JSONB, nullable, default: `{}`)

### Downgrade
Removes both columns from `user_configs` table.

## Testing the Migration

### Prerequisites
Ensure you have:
- PostgreSQL database running
- Environment variables configured (see `.env.example`)
- Alembic installed (`pip install alembic`)

### Apply Migration
```bash
cd backend
python -m alembic upgrade head
```

### Verify Migration
```bash
# Check current revision
python -m alembic current

# Should show: 003 (head)
```

### Test Rollback
```bash
# Downgrade to previous version
python -m alembic downgrade -1

# Verify we're at revision 002
python -m alembic current

# Upgrade back to head
python -m alembic upgrade head
```

### Manual Database Verification
```sql
-- Connect to your database and run:
\d user_configs

-- You should see:
-- image_preferences    | jsonb | 
-- character_profiles   | jsonb |
```

## Data Structure Examples

### image_preferences
```json
{
  "default_style": "professional",
  "preferred_sources": ["pexels", "unsplash", "pixabay"],
  "avoid_sources": ["twitter"],
  "auto_select_enabled": true,
  "pinterest_boards": [],
  "category_preferences": {
    "tech": "minimalist",
    "nature": "vibrant"
  }
}
```

### character_profiles
```json
{
  "hero": {
    "name": "Hero",
    "description": "A brave warrior with silver armor",
    "reference_images": ["https://example.com/hero.jpg"],
    "style": "anime",
    "seed": 12345,
    "negative_prompt": "blurry, low quality"
  },
  "sidekick": {
    "name": "Sidekick",
    "description": "A clever fox companion",
    "reference_images": [],
    "style": "illustrated",
    "seed": null,
    "negative_prompt": null
  }
}
```

## Related Files
- Model: `backend/app/models/config.py` (UserConfig class)
- Schemas: `backend/app/features/images/schemas.py` (UserImagePreferences, CharacterProfile)
- Tests: `backend/tests/unit/test_user_config_migration.py`

## Notes
- Both columns are nullable to support existing user records
- Default value is an empty JSON object (`{}`)
- JSONB type allows efficient querying and indexing
- No data migration needed as these are new optional features
