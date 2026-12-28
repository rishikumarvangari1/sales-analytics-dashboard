from .models import Dataset

def record_activity(user, action, details=""):
    """Record an activity using Django's logging system."""
    import logging
    logger = logging.getLogger("dashboard.audit")
    logger.info(
        "user_id=%s action=%s details=%s",
        user.pk,
        action,
        details
    )
