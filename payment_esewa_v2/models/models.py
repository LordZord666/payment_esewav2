# -*- coding: utf-8 -*-
from odoo.exceptions import ValidationError
from odoo import api, fields, models, _
from datetime import datetime
from werkzeug import urls
from werkzeug.exceptions import Forbidden
import hashlib
import hmac
import base64

import requests
from odoo.tools.float_utils import float_compare
import json
import logging
from werkzeug import urls

_logger = logging.getLogger(__name__)

class PaymentAcquirerEsewa(models.Model):
    _inherit = 'payment.provider'

    code = fields.Selection(selection_add=[('esewa-v2', 'ESewa-V2')],ondelete={'esewa-v2': 'set default'})
    esewa_merchant_code = fields.Char('Esewa Merchant Code', required_if_code='esewa-v2',
                                        groups='base.group_user')
    
    esewa_secret_key = fields.Char("Esewa Secret Key",required_if_code='esewa-v2')

  

    def _esewaV2_get_api_url(self):
        """ Return the API URL according to the provider state.

        Note: self.ensure_one()

        :return: The API URL
        :rtype: str
        """
        self.ensure_one()

        if self.state == 'enabled':
            return 'https://epay.esewa.com.np/api/epay/main/v2/form '
        else:
            return 'https://rc-epay.esewa.com.np/api/epay/main/v2/form'

    def _get_default_payment_method_codes(self):
        """ Override of `payment` to return the default payment method codes. """

        default_codes = super()._get_default_payment_method_codes()
        if self.code != 'esewa':
            return default_codes
        return  ['esewa']


class PaymentTransactionEsewa(models.Model):
    _inherit = 'payment.transaction'

    
    def _get_specific_rendering_values(self, processing_values):
        self.ensure_one()
        baseUrl=self.provider_id.get_base_url()
        res = super()._get_specific_rendering_values(processing_values)
        
        if self.provider_code != 'esewa-v2':
            return res
         
        message = f"total_amount={self.amount},transaction_uuid={self.reference},product_code={self.provider_id.esewa_merchant_code}"
        byte_key = bytes(self.provider_id.esewa_secret_key, 'utf-8')
        hmac_sha512 = hmac.new(
                byte_key,
                bytes(message, 'utf-8'),
                hashlib.sha256
            )
        result = hmac_sha512.digest()

        signature=base64.b64encode(result).decode('utf-8')


        return {
            'act_url':self.provider_id._esewaV2_get_api_url(),
            'amount':self.amount,
            'scd':self.provider_id.esewa_merchant_code,
            'reference':self.reference,
            'su':urls.url_join(baseUrl,'/esewa/v2/success'),
            'fu':urls.url_join(baseUrl,'/esewa/v2/failed'),
            'signature':signature
        }

    
    def _get_tx_from_notification_data(self, provider_code, notification_data):
        """ Override of payment to find the transaction based on Esewa data.

        :param str provider_code: The code of the provider that handled the transaction
        :param dict notification_data: The notification data sent by the provider
        :return: The transaction if found
        :rtype: recordset of `payment.transaction`
        :raise: ValidationError if the data match no transaction
        """
        tx = super()._get_tx_from_notification_data(provider_code, notification_data)
        if provider_code != 'esewa-v2' or len(tx) == 1:
            return tx
        
        reference = notification_data.get('transaction_uuid')

        tx = self.search([('reference', '=', reference), ('provider_code', '=', 'esewa-v2')])
        if not tx:
            raise ValidationError(
                "ESewa: " + _("No transaction found matching reference %s.", reference)
            )
        
        return tx

    
    def _process_notification_data(self, notification_data):
        """ Override of payment to process the transaction based on Paypal data.

        Note: self.ensure_one()

        :param dict notification_data: The notification data sent by the provider
        :return: None
        :raise: ValidationError if inconsistent data were received
        """
        super()._process_notification_data(notification_data)
        if self.provider_code != 'esewa-v2':
            return

        if not notification_data:
            self._set_canceled(_("The customer left the payment page."))
            return

        # Update the provider reference.
        txn_id = notification_data.get('transaction_code')
        
        
        self.provider_reference = txn_id

        # Force  as the payment method if it exists.
      
        self.payment_method_id = self.env['payment.method'].search(
            [('code', '=', 'esewa-v2')], limit=1
        ) or self.payment_method_id

        self._set_done()
        

    