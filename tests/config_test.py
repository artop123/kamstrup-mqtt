from app.config import load_settings
import os

def test_publish_interval_minimum():
    os.environ["PUBLISH_INTERVAL"] = "5"
    s = load_settings()

    assert (
        s.publish_interval
        == 10
    )

def test_publish_interval():
    os.environ["PUBLISH_INTERVAL"] = "15"
    s = load_settings()

    assert (
        s.publish_interval
        == 15
    )