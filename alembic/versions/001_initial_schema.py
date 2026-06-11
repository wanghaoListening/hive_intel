"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'categories',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('name_ru', sa.String(length=255), nullable=True),
        sa.Column('platform', sa.Enum('OZON', 'WILDBERRIES', 'YANDEX_MARKET', name='platform'), nullable=True),
        sa.Column('platform_category_id', sa.String(length=128), nullable=True),
        sa.Column('parent_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['parent_id'], ['categories.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_table(
        'chat_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', sa.String(length=128), nullable=True),
        sa.Column('title', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_chat_sessions_user_id'), 'chat_sessions', ['user_id'], unique=False)
    op.create_table(
        'collection_jobs',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('job_type', sa.String(length=64), nullable=False),
        sa.Column('platform', sa.String(length=32), nullable=True),
        sa.Column('status', sa.Enum('PENDING', 'RUNNING', 'COMPLETED', 'FAILED', name='jobstatus'), nullable=False),
        sa.Column('records_count', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('finished_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_collection_jobs_job_type'), 'collection_jobs', ['job_type'], unique=False)
    op.create_table(
        'keyword_dictionary',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('keyword_ru', sa.String(length=255), nullable=False),
        sa.Column('keyword_cn', sa.String(length=255), nullable=True),
        sa.Column('category_hint', sa.String(length=128), nullable=True),
        sa.Column('is_seed', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('keyword_ru', name='uq_keyword_ru'),
    )
    op.create_table(
        'recommendations',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('platform', sa.Enum('OZON', 'WILDBERRIES', 'YANDEX_MARKET', name='platform'), nullable=False),
        sa.Column('category_hint', sa.String(length=128), nullable=True),
        sa.Column('product_ids', sa.JSON(), nullable=False),
        sa.Column('params', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_recommendations_platform'), 'recommendations', ['platform'], unique=False)
    op.create_table(
        'search_trends',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('keyword', sa.String(length=255), nullable=False),
        sa.Column('search_volume', sa.Integer(), nullable=True),
        sa.Column('growth_rate_wow', sa.Float(), nullable=True),
        sa.Column('growth_rate_mom', sa.Float(), nullable=True),
        sa.Column('captured_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_search_trends_keyword'), 'search_trends', ['keyword'], unique=False)
    op.create_table(
        'social_mentions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('source', sa.Enum('VK', 'REDDIT', 'YANDEX_SEARCH', name='trendsource'), nullable=False),
        sa.Column('external_id', sa.String(length=128), nullable=False),
        sa.Column('keyword', sa.String(length=255), nullable=False),
        sa.Column('title', sa.String(length=512), nullable=True),
        sa.Column('text_summary', sa.Text(), nullable=True),
        sa.Column('engagement', sa.Integer(), nullable=True),
        sa.Column('url', sa.String(length=1024), nullable=True),
        sa.Column('captured_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_social_mentions_keyword'), 'social_mentions', ['keyword'], unique=False)
    op.create_index(op.f('ix_social_mentions_source'), 'social_mentions', ['source'], unique=False)
    op.create_table(
        'trend_signals',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('source', sa.Enum('VK', 'REDDIT', 'YANDEX_SEARCH', name='trendsource'), nullable=False),
        sa.Column('keyword', sa.String(length=255), nullable=False),
        sa.Column('volume', sa.Integer(), nullable=True),
        sa.Column('engagement', sa.Integer(), nullable=True),
        sa.Column('growth_rate_7d', sa.Float(), nullable=True),
        sa.Column('raw_payload', sa.JSON(), nullable=True),
        sa.Column('captured_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_trend_signals_keyword'), 'trend_signals', ['keyword'], unique=False)
    op.create_index(op.f('ix_trend_signals_source'), 'trend_signals', ['source'], unique=False)
    op.create_table(
        'chat_messages',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('role', sa.String(length=32), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tool_calls', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['chat_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_chat_messages_session_id'), 'chat_messages', ['session_id'], unique=False)
    op.create_table(
        'products',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('platform', sa.Enum('OZON', 'WILDBERRIES', 'YANDEX_MARKET', name='platform'), nullable=False),
        sa.Column('platform_product_id', sa.String(length=128), nullable=False),
        sa.Column('title', sa.String(length=512), nullable=False),
        sa.Column('title_ru', sa.String(length=512), nullable=True),
        sa.Column('category_id', sa.Integer(), nullable=True),
        sa.Column('price_rub', sa.Float(), nullable=True),
        sa.Column('price_cny', sa.Float(), nullable=True),
        sa.Column('currency', sa.String(length=8), nullable=False),
        sa.Column('image_url', sa.String(length=1024), nullable=True),
        sa.Column('sku', sa.String(length=128), nullable=True),
        sa.Column('url', sa.String(length=1024), nullable=True),
        sa.Column('trend_score', sa.Float(), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=True),
        sa.Column('margin_estimate', sa.Float(), nullable=True),
        sa.Column('competition_level', sa.String(length=32), nullable=True),
        sa.Column('raw_data', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['category_id'], ['categories.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('platform', 'platform_product_id', name='uq_platform_product'),
    )
    op.create_index(op.f('ix_products_category_id'), 'products', ['category_id'], unique=False)
    op.create_index(op.f('ix_products_platform'), 'products', ['platform'], unique=False)
    op.create_index(op.f('ix_products_trend_score'), 'products', ['trend_score'], unique=False)
    op.create_table(
        'product_snapshots',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('product_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('price_rub', sa.Float(), nullable=True),
        sa.Column('sales_rank', sa.Integer(), nullable=True),
        sa.Column('review_count', sa.Integer(), nullable=True),
        sa.Column('rating', sa.Float(), nullable=True),
        sa.Column('sales_velocity_proxy', sa.Float(), nullable=True),
        sa.Column('captured_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['product_id'], ['products.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_product_snapshots_product_id'), 'product_snapshots', ['product_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_product_snapshots_product_id'), table_name='product_snapshots')
    op.drop_table('product_snapshots')
    op.drop_index(op.f('ix_products_trend_score'), table_name='products')
    op.drop_index(op.f('ix_products_platform'), table_name='products')
    op.drop_index(op.f('ix_products_category_id'), table_name='products')
    op.drop_table('products')
    op.drop_index(op.f('ix_chat_messages_session_id'), table_name='chat_messages')
    op.drop_table('chat_messages')
    op.drop_index(op.f('ix_trend_signals_source'), table_name='trend_signals')
    op.drop_index(op.f('ix_trend_signals_keyword'), table_name='trend_signals')
    op.drop_table('trend_signals')
    op.drop_index(op.f('ix_social_mentions_source'), table_name='social_mentions')
    op.drop_index(op.f('ix_social_mentions_keyword'), table_name='social_mentions')
    op.drop_table('social_mentions')
    op.drop_index(op.f('ix_search_trends_keyword'), table_name='search_trends')
    op.drop_table('search_trends')
    op.drop_index(op.f('ix_recommendations_platform'), table_name='recommendations')
    op.drop_table('recommendations')
    op.drop_table('keyword_dictionary')
    op.drop_index(op.f('ix_collection_jobs_job_type'), table_name='collection_jobs')
    op.drop_table('collection_jobs')
    op.drop_index(op.f('ix_chat_sessions_user_id'), table_name='chat_sessions')
    op.drop_table('chat_sessions')
    op.drop_table('categories')
