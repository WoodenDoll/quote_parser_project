"""initial schema

Revision ID: 001
Revises: 
Create Date: 2025-11-26 17:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """创建futures_quotes表"""
    op.create_table(
        'futures_quotes',
        sa.Column('id', sa.BigInteger(), nullable=False, comment='主键ID'),
        
        # PCAP包元数据
        sa.Column('capture_timestamp', sa.TIMESTAMP(), nullable=False, comment='PCAP包捕获时间戳（微秒精度）'),
        sa.Column('source_ip', sa.String(length=45), nullable=True, comment='源IP地址（支持IPv6）'),
        sa.Column('source_port', sa.Integer(), nullable=True, comment='源端口'),
        sa.Column('dest_ip', sa.String(length=45), nullable=True, comment='目标IP地址'),
        sa.Column('dest_port', sa.Integer(), nullable=True, comment='目标端口'),
        
        # 行情数据字段
        sa.Column('sequence', sa.Integer(), nullable=False, comment='序号'),
        sa.Column('exchange_id', sa.CHAR(length=1), nullable=False, comment='市场标识：1=上期所, 2=金属指数, 7=能源'),
        sa.Column('channel_id', sa.SmallInteger(), nullable=False, comment='通道号'),
        sa.Column('symbol', sa.String(length=8), nullable=False, comment='合约名称'),
        
        # 更新时间字段
        sa.Column('update_time_h', sa.SmallInteger(), nullable=False, comment='更新时间-时'),
        sa.Column('update_time_m', sa.SmallInteger(), nullable=False, comment='更新时间-分'),
        sa.Column('update_time_s', sa.SmallInteger(), nullable=False, comment='更新时间-秒'),
        sa.Column('snap_millisec', sa.SmallInteger(), nullable=False, comment='毫秒'),
        
        # 价格和成交信息
        sa.Column('last_px', sa.Float(precision=53), nullable=True, comment='最新价'),
        sa.Column('volume', sa.Integer(), nullable=True, comment='成交量'),
        sa.Column('turnover', sa.Float(precision=53), nullable=True, comment='成交额'),
        sa.Column('open_interest', sa.Float(precision=53), nullable=True, comment='持仓量'),
        
        # 买盘五档
        sa.Column('bid1_px', sa.Float(precision=53), nullable=True, comment='买一价'),
        sa.Column('bid1_share', sa.Integer(), nullable=True, comment='买一量'),
        sa.Column('bid2_px', sa.Float(precision=53), nullable=True, comment='买二价'),
        sa.Column('bid2_share', sa.Integer(), nullable=True, comment='买二量'),
        sa.Column('bid3_px', sa.Float(precision=53), nullable=True, comment='买三价'),
        sa.Column('bid3_share', sa.Integer(), nullable=True, comment='买三量'),
        sa.Column('bid4_px', sa.Float(precision=53), nullable=True, comment='买四价'),
        sa.Column('bid4_share', sa.Integer(), nullable=True, comment='买四量'),
        sa.Column('bid5_px', sa.Float(precision=53), nullable=True, comment='买五价'),
        sa.Column('bid5_share', sa.Integer(), nullable=True, comment='买五量'),
        
        # 卖盘五档
        sa.Column('ask1_px', sa.Float(precision=53), nullable=True, comment='卖一价'),
        sa.Column('ask1_share', sa.Integer(), nullable=True, comment='卖一量'),
        sa.Column('ask2_px', sa.Float(precision=53), nullable=True, comment='卖二价'),
        sa.Column('ask2_share', sa.Integer(), nullable=True, comment='卖二量'),
        sa.Column('ask3_px', sa.Float(precision=53), nullable=True, comment='卖三价'),
        sa.Column('ask3_share', sa.Integer(), nullable=True, comment='卖三量'),
        sa.Column('ask4_px', sa.Float(precision=53), nullable=True, comment='卖四价'),
        sa.Column('ask4_share', sa.Integer(), nullable=True, comment='卖四量'),
        sa.Column('ask5_px', sa.Float(precision=53), nullable=True, comment='卖五价'),
        sa.Column('ask5_share', sa.Integer(), nullable=True, comment='卖五量'),
        
        # 保留字段和元数据
        sa.Column('reserve', sa.LargeBinary(length=1), nullable=True, comment='保留字段'),
        sa.Column('source_file', sa.String(length=255), nullable=True, comment='来源PCAP文件名'),
        sa.Column('endianness', sa.CHAR(length=1), server_default='<', nullable=True, comment='数据字节序：< 小端序, > 大端序'),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True, comment='记录创建时间'),
        
        sa.PrimaryKeyConstraint('id'),
        comment='期货Level2行情数据表'
    )
    
    # 创建索引
    op.create_index('idx_symbol', 'futures_quotes', ['symbol'])
    op.create_index('idx_capture_time', 'futures_quotes', ['capture_timestamp'])
    op.create_index('idx_symbol_capture_time', 'futures_quotes', ['symbol', 'capture_timestamp'])
    op.create_index('idx_exchange', 'futures_quotes', ['exchange_id'])
    op.create_index('idx_exchange_symbol', 'futures_quotes', ['exchange_id', 'symbol'])


def downgrade() -> None:
    """删除futures_quotes表"""
    op.drop_index('idx_exchange_symbol', table_name='futures_quotes')
    op.drop_index('idx_exchange', table_name='futures_quotes')
    op.drop_index('idx_symbol_capture_time', table_name='futures_quotes')
    op.drop_index('idx_capture_time', table_name='futures_quotes')
    op.drop_index('idx_symbol', table_name='futures_quotes')
    op.drop_table('futures_quotes')

