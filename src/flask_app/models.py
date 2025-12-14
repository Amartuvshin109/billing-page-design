"""
Database Models
SQLAlchemy ORM models for billing_db
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    """Хэрэглэгч (users хүснэгт)"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    phone = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(100), nullable=True, index=True)
    account_id = db.Column(db.String(50), unique=True, nullable=True, index=True)
    type = db.Column(db.Enum('PREPAID', 'POSTPAID'), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    voice_price = db.Column(db.Integer, nullable=False, default=60)
    sms_price = db.Column(db.Integer, nullable=False, default=20)
    balance = db.Column(db.Integer, nullable=False, default=0)
    credit_limit = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # OAuth 2.0 Fields
    oauth_provider = db.Column(db.String(20), nullable=True)  # 'google', 'facebook', 'apple'
    oauth_id = db.Column(db.String(255), nullable=True, index=True)  # Google User ID
    avatar_url = db.Column(db.String(500), nullable=True)  # Profile picture URL
    
    # Relationships - Foreign Key байхгүй тул primaryjoin ашиглах
    call_records = db.relationship(
        'CallCDR',
        primaryjoin='User.phone == foreign(CallCDR.src_id)',
        backref='caller',
        lazy='dynamic'
    )
    sms_records = db.relationship(
        'SmsCDR',
        primaryjoin='User.phone == foreign(SmsCDR.src_id)',
        backref='sender',
        lazy='dynamic'
    )
    topup_records = db.relationship(
        'TopupLog',
        primaryjoin='User.phone == foreign(TopupLog.phone)',
        backref='user',
        lazy='dynamic'
    )
    monthly_bills = db.relationship(
        'MonthlyBill',
        primaryjoin='User.phone == foreign(MonthlyBill.phone)',
        backref='user',
        lazy='dynamic'
    )
    
    def __repr__(self):
        return f'<User {self.phone} - {self.name}>'
    
    def to_dict(self):
        """Dictionary хэлбэрээр буцаах"""
        return {
            'id': self.id,
            'phone': self.phone,
            'name': self.name,
            'email': self.email,
            'account_id': self.account_id,
            'type': self.type,
            'balance': self.balance,
            'credit_limit': self.credit_limit,
            'voice_price': self.voice_price,
            'sms_price': self.sms_price,
            'oauth_provider': self.oauth_provider,
            'oauth_id': self.oauth_id,
            'avatar_url': self.avatar_url,
            'created_at': self.created_at.strftime('%Y-%m-%d') if self.created_at else None
        }


class CallCDR(db.Model):
    """Дуудлагын бичлэг (call_cdr хүснэгт)"""
    __tablename__ = 'call_cdr'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    src_id = db.Column(db.String(20), nullable=False, index=True)
    dst_id = db.Column(db.String(20), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, default='ANSWERED')
    called_sec = db.Column(db.Integer, nullable=False, default=0)
    call_charge = db.Column(db.Integer, nullable=False, default=0)
    call_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<CallCDR {self.src_id} -> {self.dst_id} ({self.called_sec}s)>'
    
    def to_dict(self):
        """Dictionary хэлбэрээр буцаах"""
        return {
            'id': self.id,
            'date': self.call_date.strftime('%Y-%m-%d %H:%M') if self.call_date else '',
            'number': self.dst_id,
            'duration': self.called_sec,
            'cost': self.call_charge,
            'status': self.status
        }


class SmsCDR(db.Model):
    """SMS бичлэг (sms_cdr хүснэгт)"""
    __tablename__ = 'sms_cdr'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    src_id = db.Column(db.String(20), nullable=False, index=True)
    dst_id = db.Column(db.String(20), nullable=False, index=True)
    sms_charge = db.Column(db.Integer, nullable=False, default=0)
    sms_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<SmsCDR {self.src_id} -> {self.dst_id}>'
    
    def to_dict(self):
        """Dictionary хэлбэрээр буцаах"""
        return {
            'id': self.id,
            'date': self.sms_date.strftime('%Y-%m-%d %H:%M') if self.sms_date else '',
            'number': self.dst_id,
            'count': 1,  # SMS тоо (одоогоор 1)
            'cost': self.sms_charge,
            'status': 'SENT'  # Default
        }


class TopupLog(db.Model):
    """Цэнэглэлтийн түүх (topup_logs хүснэгт)"""
    __tablename__ = 'topup_logs'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    phone = db.Column(db.String(20), nullable=False, index=True)
    amount = db.Column(db.Integer, nullable=False, default=0)
    source = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<TopupLog {self.phone} +{self.amount}₮>'
    
    def to_dict(self):
        """Dictionary хэлбэрээр буцаах"""
        # Source-ыг method нэр болгох
        method = 'Card'
        method_mn = 'Карт'
        
        if self.source:
            source_lower = self.source.lower()
            if 'admin' in source_lower or 'manual' in source_lower:
                method = 'Account'
                method_mn = 'Данс'
        
        return {
            'id': self.id,
            'date': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else '',
            'amount': self.amount,
            'method': method,
            'method_mn': method_mn,
            'status': 'SUCCESS'
        }


class MonthlyBill(db.Model):
    """Сарын төлбөр (monthly_bills хүснэгт - POSTPAID хэрэглэгчдэд)"""
    __tablename__ = 'monthly_bills'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    phone = db.Column(db.String(20), db.ForeignKey('users.phone'), nullable=False, index=True)
    year = db.Column(db.Integer, nullable=False)
    month = db.Column(db.Integer, nullable=False)
    month_name_mn = db.Column(db.String(50), nullable=False)
    month_name_en = db.Column(db.String(50), nullable=False)
    credit_limit = db.Column(db.Integer, nullable=False, default=0)
    billed_amount = db.Column(db.Integer, nullable=False, default=0)
    paid_amount = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.Enum('PAID', 'UNPAID', 'OVERDUE'), nullable=False, default='UNPAID')
    due_date = db.Column(db.Date, nullable=True)
    paid_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<MonthlyBill {self.phone} {self.year}-{self.month:02d} ({self.status})>'
    
    def to_dict(self):
        """Dictionary хэлбэрээр буцаах"""
        return {
            'id': self.id,
            'month': f'{self.year}-{self.month:02d}',
            'month_name_mn': self.month_name_mn,
            'month_name_en': self.month_name_en,
            'credit_limit': self.credit_limit,
            'billed': self.billed_amount,
            'status': self.status
        }
    
    def to_dict_prepaid(self):
        """PREPAID хэлбэрээр буцаах (recharged, spent, remaining)"""
        # PREPAID-д monthly_bills байхгүй, гэхдээ format өөр
        # Энэ нь topup_logs + usage-аас тооцоолох хэрэгтэй
        return {
            'month': f'{self.year}-{self.month:02d}',
            'month_name_mn': self.month_name_mn,
            'month_name_en': self.month_name_en,
            'recharged': self.paid_amount,  # Temporary
            'spent': self.billed_amount,
            'remaining': self.paid_amount - self.billed_amount
        }


class AuthUser(db.Model):
    """Админ хэрэглэгч (auth_users хүснэгт)"""
    __tablename__ = 'auth_users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AuthUser {self.username}>'
    
    def to_dict(self):
        """Dictionary хэлбэрээр буцаах"""
        return {
            'id': self.id,
            'username': self.username,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None
        }