from alembic import op

revision = "003"
down_revision = "002"


def upgrade() -> None:
    op.execute("""ALTER TABLE users
      ADD COLUMN role varchar(16) NOT NULL DEFAULT 'member' CHECK(role IN ('member','librarian')),
      ADD COLUMN password_hash varchar(128),
      ADD COLUMN is_active boolean NOT NULL DEFAULT false,
      ADD CONSTRAINT active_hash CHECK(NOT is_active OR password_hash IS NOT NULL)""")
    op.execute("CREATE UNIQUE INDEX ux_email_lower ON users (lower(email))")


def downgrade() -> None:
    op.drop_index("ux_email_lower")
    op.execute(
        "ALTER TABLE users DROP CONSTRAINT active_hash, DROP COLUMN is_active, DROP COLUMN password_hash, DROP COLUMN role"
    )
