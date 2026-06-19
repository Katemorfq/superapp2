import pytest
from unittest.mock import patch, Mock
from utilities.currency.currency_widget import CurrencyWidget

class TestCurrency:
    @patch('utilities.currency.currency_widget.requests.get')
    def test_load_data_fetches_rates(self, mock_get, qapp):
        mock_resp = Mock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "Valute": {
                "USD": {"Value": 75.5, "Nominal": 1}
            }
        }
        mock_get.return_value = mock_resp

        widget = CurrencyWidget()
        # Устанавливаем даты на один день
        widget.start.setDate(widget.start.date())
        widget.end.setDate(widget.start.date())
        widget.load_data()

        # Проверяем, что на графике появилась линия
        assert len(widget.ax.lines) > 0
        # И что данные не пустые
        ydata = widget.ax.lines[0].get_ydata()
        assert len(ydata) == 1
        assert ydata[0] == 75.5