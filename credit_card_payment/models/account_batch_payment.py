# -*- coding: utf-8 -*-
from odoo import models, fields, api


class AccountBatchPayment(models.Model):
    _inherit = 'account.batch.payment'

    def unlink(self):
        """Sobreescribe unlink para desmarcar pagos liquidados antes de eliminar."""
        for batch in self:
            if batch.state != 'draft' and batch.has_credit_card_payments:
                batch.payment_ids.write({'cc_is_settled': False})
        return super(AccountBatchPayment, self).unlink()

    # Relación con los gastos y retenciones de tarjetas de crédito
    credit_card_expense_ids = fields.One2many(
        'credit.card.expense',
        'batch_payment_id',
        string='Gastos y Retenciones de Tarjeta'
    )
    
    # Campo computado para saber si tiene pagos con tarjeta de crédito
    has_credit_card_payments = fields.Boolean(
        string='Tiene Pagos con Tarjeta de Crédito',
        compute='_compute_has_credit_card_payments',
        store=True
    )
    
    # Totales computados
    total_credit_card_expenses = fields.Monetary(
        string='Total Gastos y Retenciones',
        compute='_compute_credit_card_totals',
        currency_field='currency_id'
    )
    
    net_amount_after_expenses = fields.Monetary(
        string='Monto Neto después de Gastos',
        compute='_compute_credit_card_totals',
        currency_field='currency_id'
    )
    
    expense_move_id = fields.Many2one(
        'account.move',
        string='Asiento de Gastos',
        readonly=True,
        copy=False
    )

    def action_create_expense_move(self):
        """Crea el asiento contable para los gastos y retenciones."""
        self.ensure_one()
        if not self.credit_card_expense_ids:
            return
            
        if self.expense_move_id:
            return

        # Determinar la cuenta de contrapartida (Haber)
        # Usamos la cuenta de pagos pendientes del primer pago si existe,
        # o la cuenta por defecto del diario
        credit_account = False
        if self.payment_ids:
            # Intentar obtener la cuenta de outstanding del primer pago
            # En Odoo 18/17 esto suele estar en outstanding_account_id del pago
            # o se deriva del journal/payment method
            payment = self.payment_ids[0]
            # Intentamos acceder a outstanding_account_id si existe (depende de versión/localización)
            if hasattr(payment, 'outstanding_account_id') and payment.outstanding_account_id:
                credit_account = payment.outstanding_account_id
            # Si no, intentamos destination_account_id (para inbound suele ser outstanding)
            elif payment.destination_account_id:
                credit_account = payment.destination_account_id
        
        if not credit_account:
            # Fallback a la cuenta del diario
            credit_account = self.journal_id.default_account_id

        if not credit_account:
            raise models.ValidationError(
                "No se pudo determinar la cuenta de contrapartida para los gastos. "
                "Asegúrese de que el diario o los pagos tengan configurada una cuenta."
            )

        # Crear líneas del asiento
        move_lines = []
        total_credit = 0.0
        name = f"Gastos/Retenciones Lote {self.name}"

        # Líneas de débito (Gastos)
        for expense in self.credit_card_expense_ids:
            amount = expense.amount
            if amount > 0:
                line_vals = {
                    'name': f"{expense.description} - {expense.cc_coupon_number or ''}",
                    'account_id': expense.account_id.id,
                    'debit': amount,
                    'credit': 0.0,
                    'currency_id': self.currency_id.id,
                    'partner_id': expense.partner_id.id if expense.partner_id else False,
                }
                # if expense.tax_id:
                #     line_vals['tax_ids'] = [(4, expense.tax_id.id)]
                
                move_lines.append((0, 0, line_vals))
                total_credit += amount

        # Línea de crédito (Contrapartida en cuenta de pagos pendientes)
        if total_credit > 0:
            move_lines.append((0, 0, {
                'name': name,
                'account_id': credit_account.id,
                'debit': 0.0,
                'credit': total_credit,
                'currency_id': self.currency_id.id,
            }))

            # Crear el asiento
            move_vals = {
                'ref': name,
                'date': self.date,
                'journal_id': self.journal_id.id,
                'line_ids': move_lines,
                'move_type': 'entry',
            }
            
            move = self.env['account.move'].create(move_vals)
            move.action_post()
            self.expense_move_id = move.id

    def action_cancel_expense_move(self):
        """Cancela y elimina el asiento de gastos para permitir correcciones."""
        self.ensure_one()
        if self.expense_move_id:
            # Si el asiento está publicado, intentar revertirlo a borrador
            if self.expense_move_id.state == 'posted':
                self.expense_move_id.button_draft()
            
            # Eliminar el asiento
            self.expense_move_id.unlink()
            self.expense_move_id = False

    def validate_batch(self):
        """Sobreescribe validación para crear asiento de gastos automáticamente."""
        res = super(AccountBatchPayment, self).validate_batch()
        if self.has_credit_card_payments:
            # Marcar pagos como liquidados
            self.payment_ids.write({'cc_is_settled': True})
            
            if self.credit_card_expense_ids:
                self.action_create_expense_move()
                self.create_bank_statement_line()
        return res

    def action_cancel(self):
        """Sobreescribe cancelación para desmarcar pagos liquidados."""
        res = super(AccountBatchPayment, self).action_cancel()
        for batch in self:
            if batch.has_credit_card_payments:
                batch.payment_ids.write({'cc_is_settled': False})
                # También cancelar el asiento de gastos si existe
                if batch.expense_move_id:
                    batch.action_cancel_expense_move()
        return res

    def create_bank_statement_line(self):
        """Crea una línea de extracto bancario con el neto."""
        self.ensure_one()
        if not self.journal_id:
            return
            
        net_amount = self.net_amount_after_expenses
        if net_amount == 0:
            return
        
        vals = {
            'date': self.date,
            'journal_id': self.journal_id.id,
            'amount': net_amount,
            'payment_ref': f"Lote {self.name} - Acreditación Tarjeta",
            'ref': self.name,
        }
        self.env['account.bank.statement.line'].create(vals)
    
    @api.depends('payment_ids', 'payment_ids.is_credit_card_journal')
    def _compute_has_credit_card_payments(self):
        """Determina si el batch tiene pagos con tarjeta de crédito."""
        for batch in self:
            batch.has_credit_card_payments = any(
                payment.is_credit_card_journal 
                for payment in batch.payment_ids
            )
    
    @api.depends('credit_card_expense_ids', 'credit_card_expense_ids.amount', 'amount')
    def _compute_credit_card_totals(self):
        """Calcula los totales de gastos y el monto neto."""
        for batch in self:
            total_expenses = sum(batch.credit_card_expense_ids.mapped('amount'))
            batch.total_credit_card_expenses = total_expenses
            batch.net_amount_after_expenses = batch.amount - total_expenses
