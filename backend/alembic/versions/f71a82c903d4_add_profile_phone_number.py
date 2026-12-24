
from alembic import op
import sqlalchemy as sa

revision = "f71a82c903d4"
down_revision = "b3f8d2c079ea"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "user_profiles",
        sa.Column(
            "phone_number",
            sa.String(length=16),
            nullable=True,
        ),
    )


def downgrade():
    op.drop_column(
        "user_profiles",
        "phone_number",
    )
