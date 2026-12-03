from unittest.mock import AsyncMock

import pytest

from shop.services import AsyncPaymentStatus


@pytest.mark.asyncio
async def test_async_payment_status():
    client = AsyncMock()
    client.fetch_status.return_value = {"status": "paid"}
    result = await AsyncPaymentStatus(client).get_status("PAY-001")
    assert result == "paid"
    client.fetch_status.assert_awaited_once_with("PAY-001")


@pytest.mark.asyncio
async def test_async_payment_status_propagates_network_error():
    client = AsyncMock()
    client.fetch_status.side_effect = ConnectionError("Network error")
    with pytest.raises(ConnectionError, match="Network error"):
        await AsyncPaymentStatus(client).get_status("PAY-001")
