import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier

from agentops.shared.registry import ModelRegistry
from agentops.shared.storage import LocalStorage, ObjectNotFound


@pytest.fixture
def storage(tmp_path):
    return LocalStorage(tmp_path)


def test_bytes_json_and_frames_round_trip(storage):
    storage.put_bytes("raw", "a/b.bin", b"hello")
    storage.put_json("reports", "r.json", {"x": 1})
    frame = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    storage.put_frame("datasets", "d/train.csv", frame)

    assert storage.get_bytes("raw", "a/b.bin") == b"hello"
    assert storage.get_json("reports", "r.json") == {"x": 1}
    pd.testing.assert_frame_equal(storage.get_frame("datasets", "d/train.csv"), frame)
    assert storage.exists("raw", "a/b.bin")
    assert storage.list_keys("datasets", "d/") == ["d/train.csv"]


def test_missing_object_raises(storage):
    with pytest.raises(ObjectNotFound):
        storage.get_bytes("raw", "nope.csv")


def test_keys_cannot_escape_the_storage_root(storage):
    with pytest.raises(ValueError):
        storage.put_bytes("raw", "../outside.txt", b"x")


def test_registry_versions_and_production_pointer(storage):
    registry = ModelRegistry(storage, "adult-income")
    model = DummyClassifier(strategy="most_frequent").fit([[0], [1]], [0, 0])

    v1 = registry.register(model, {"metrics": {"accuracy": 0.8}})
    v2 = registry.register(model, {"metrics": {"accuracy": 0.9}})

    assert (v1, v2) == (1, 2)
    assert registry.metadata(2)["metrics"] == {"accuracy": 0.9}
    assert registry.metadata(2)["version"] == 2
    assert registry.load_model(1).predict([[5]]).tolist() == [0]
    assert registry.production() is None

    registry.set_production(2, {"image": "adult-income:v2"})

    assert registry.production()["version"] == 2
    assert registry.list_versions() == [1, 2]
