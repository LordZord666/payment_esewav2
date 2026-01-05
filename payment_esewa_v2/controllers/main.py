# -*- coding: utf-8 -*-
import base64
import json
import logging

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class EsewaController(http.Controller):

    @http.route('/esewa/v2/success', type='http', auth='public', methods=['GET'], csrf=False)
    def payment_success_esewa(self, data=None, **post):
        _logger.info("eSewa success callback received. Raw data=%s", data)

        if not data:
            _logger.error("eSewa success called without data")
            return request.redirect('/payment/status')

        try:
            payload = json.loads(base64.b64decode(data).decode('utf-8'))
            _logger.info("Decoded eSewa payload:\n%s", payload)

            tx_sudo = request.env['payment.transaction'].sudo()._get_tx_from_notification_data(
                'esewa-v2', payload
            )

            tx_sudo._handle_notification_data('esewa-v2', payload)

        except Exception as e:
            _logger.exception("Error while processing eSewa success callback")
            return request.redirect('/payment/status')

        return request.redirect('/payment/status')


    @http.route('/esewa/v2/failed', type='http', auth='public', methods=['GET'], csrf=False)
    def payment_failure_esewa(self, **post):
        _logger.warning("eSewa payment failed. Data=%s", post)
        return request.redirect('/payment/status')
