from unittest.mock import patch

import pytest

from impc_api.batch_solr_request import batch_solr_request
from impc_api.solr_request import batch_request
from impc_api.utils.validators import validate_batch_size


@pytest.mark.parametrize("batch_size", [1, 5000])
def test_validate_batch_size_accepts_positive_values(batch_size):
    validate_batch_size(batch_size)


# A batch size below 1 never advances the pagination, so it must be rejected
# before any request is made. Otherwise, the same request is repeated forever.
@pytest.mark.parametrize("batch_size", [0, -1])
@pytest.mark.parametrize("download", [True, False])
def test_batch_solr_request_rejects_invalid_batch_size(batch_size, download):
    params = {"q": "*:*"}
    with patch("requests.get") as mock_get:
        with pytest.raises(ValueError, match="batch_size must be 1 or greater"):
            batch_solr_request(
                core="test_core",
                params=params,
                download=download,
                batch_size=batch_size,
            )
    mock_get.assert_not_called()
    # The params passed by the user are left untouched
    assert params == {"q": "*:*"}


@pytest.mark.parametrize("batch_size", [0, -1])
def test_batch_request_rejects_invalid_batch_size(batch_size):
    with patch("requests.get") as mock_get:
        with pytest.raises(ValueError, match="batch_size must be 1 or greater"):
            batch_request(
                core="test_core", params={"q": "*:*"}, batch_size=batch_size
            )
    mock_get.assert_not_called()
