from routes.auth import auth_bp
from routes.notice import notice_bp
from routes.repair import repair_bp
from routes.complaint import complaint_bp
from routes.owner import owner_bp
from routes.house import house_bp
from routes.payment import payment_bp
from routes.stats import stats_bp

__all__ = [
    'auth_bp',
    'notice_bp',
    'repair_bp',
    'complaint_bp',
    'owner_bp',
    'house_bp',
    'payment_bp',
    'stats_bp'
]
