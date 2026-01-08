"""
Pytest fixtures and configuration for account service
"""
import pytest
import logging
from flask import Flask
from service import config
from service.models import db, Account


@pytest.fixture(scope="session")
def app_instance():
    """Create and configure a test Flask app instance"""
    test_app = Flask("test_service")
    test_app.config.from_object(config)
    test_app.config["TESTING"] = True
    test_app.config["DEBUG"] = False
    test_app.logger.setLevel(logging.CRITICAL)
    
    # Initialize database extension
    db.init_app(test_app)
    
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.drop_all()


@pytest.fixture(scope="function", autouse=True)
def clear_db(app_instance):
    """Clear all data between tests"""
    with app_instance.app_context():
        db.session.query(Account).delete()
        db.session.commit()
