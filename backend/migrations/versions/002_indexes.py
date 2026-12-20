from alembic import op

revision = "002"
down_revision = "001"


def upgrade() -> None:
    op.execute("""CREATE INDEX ix_catalog ON books (author_id, year DESC, id)""")
    op.execute(
        """CREATE INDEX ix_overdue ON loans (due_on) WHERE returned_on IS NULL"""
    )


def downgrade() -> None:
    op.drop_index("ix_overdue")
    op.drop_index("ix_catalog")
