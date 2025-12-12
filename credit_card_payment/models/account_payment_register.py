# -*- coding: utf-8 -*-
from odoo import models, fields, api


class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'

    cc_batch_number = fields.Char(string='Lote')
    cc_coupon_number = fields.Char(string='Número de Cupón')
    cc_accreditation_date = fields.Date(string='Fecha de Acreditación Probable')
    
    is_credit_card_journal = fields.Boolean(
        related='journal_id.is_credit_card',
        readonly=True
    )

    def _create_payment_vals_from_wizard(self, batch_result):
        payment_vals = super()._create_payment_vals_from_wizard(batch_result)
        if self.is_credit_card_journal:
            payment_vals.update({
                'cc_batch_number': self.cc_batch_number,
                'cc_coupon_number': self.cc_coupon_number,
                'cc_accreditation_date': self.cc_accreditation_date,
            })
        return payment_vals
