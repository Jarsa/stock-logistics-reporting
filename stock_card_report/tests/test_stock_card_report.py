# Copyright 2019 Ecosoft Co., Ltd. (http://ecosoft.co.th)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

import logging
import time

from odoo import fields
from odoo.tests import common, tagged

_logger = logging.getLogger(__name__)


@tagged("post_install", "-at_install")
class TestStockCard(common.TransactionCase):
    def setUp(self):
        super().setUp()

        # Create uom:
        uom_id = self.ref("uom.product_uom_unit")

        # Create products:
        self.product_A = self.env["product.product"].create(
            {
                "name": "Product A",
                "type": "consu",
                "is_storable": True,
                "uom_id": uom_id,
            }
        )

        # Create location:
        self.location_1 = self.env.ref("stock.stock_location_stock")
        self.location_2 = self.env.ref("stock.stock_location_customers")

        # Create operation type:
        operation_type = self.env.ref("stock.picking_type_in")

        # Create stock picking:
        picking = self.env["stock.picking"].create(
            {
                "location_id": self.location_2.id,
                "location_dest_id": self.location_1.id,
                "picking_type_id": operation_type.id,
            }
        )
        self.env["stock.move"].create(
            {
                "product_id": self.product_A.id,
                "product_uom_qty": 50.000,
                "uom_id": self.product_A.uom_id.id,
                "picking_id": picking.id,
                "location_id": self.location_2.id,
                "location_dest_id": self.location_1.id,
            }
        )
        picking.action_confirm()
        picking.move_ids.quantity = 50.000
        picking.button_validate()

        self.model = self._getReportModel()

        self.qweb_report_name = self._getQwebReportName()
        self.xlsx_report_name = self._getXlsxReportName()
        self.xlsx_action_name = self._getXlsxReportActionName()

        self.report_title = self._getReportTitle()

        self.base_filters = self._getBaseFilters()

        self.report = self.model.create(self.base_filters)
        self.report._compute_results()

    def test_html(self):
        html = self.env["ir.actions.report"]._render_qweb_html(
            self.qweb_report_name, self.report.ids
        )[0]
        self.assertIn(self.product_A.name, html.decode())

    def test_qweb(self):
        pdf = self.env["ir.actions.report"]._render_qweb_pdf(
            self.qweb_report_name, res_ids=self.report.ids
        )[0]
        self.assertTrue(pdf)

    def test_xlsx(self):
        xlsx = self.env["ir.actions.report"]._render_xlsx(
            self.xlsx_report_name, self.report.ids, None
        )
        self.assertEqual(xlsx[1], "xlsx")

    def test_print(self):
        self.report.print_report("qweb")
        self.report.print_report("xlsx")

    def _getReportModel(self):
        return self.env["report.stock.card.report"]

    def _getQwebReportName(self):
        return "stock_card_report.report_stock_card_report_pdf"

    def _getXlsxReportName(self):
        return "stock_card_report.report_stock_card_report_xlsx"

    def _getXlsxReportActionName(self):
        return "stock_card_report.action_report_stock_card_report_xlsx"

    def _getReportTitle(self):
        return "Stock Card Report"

    def _getBaseFilters(self):
        return {
            "product_ids": [(6, 0, [self.product_A.id])],
            "location_id": self.location_1.id,
        }


@tagged("post_install", "-at_install")
class TestStockCardReport(common.TransactionCase):
    def setUp(self):
        super().setUp()

        # Create uom:
        uom_id = self.ref("uom.product_uom_unit")

        # Create products:
        self.product_A = self.env["product.product"].create(
            {
                "name": "Product A",
                "type": "consu",
                "is_storable": True,
                "uom_id": uom_id,
            }
        )
        self.product_B = self.env["product.product"].create(
            {
                "name": "Product B",
                "type": "consu",
                "is_storable": True,
                "uom_id": uom_id,
            }
        )

        # Create location:
        self.location_1 = self.env.ref("stock.stock_location_stock")
        self.location_2 = self.env.ref("stock.stock_location_customers")

        # Create operation type:
        operation_type = self.env.ref("stock.picking_type_in")

        # Create stock picking:
        picking_1 = self.env["stock.picking"].create(
            {
                "location_id": self.location_2.id,
                "location_dest_id": self.location_1.id,
                "picking_type_id": operation_type.id,
            }
        )
        self.env["stock.move"].create(
            {
                "product_id": self.product_A.id,
                "product_uom_qty": 50.000,
                "uom_id": self.product_A.uom_id.id,
                "picking_id": picking_1.id,
                "location_id": self.location_2.id,
                "location_dest_id": self.location_1.id,
            }
        )
        picking_1.action_confirm()
        picking_1.move_ids.quantity = 50.000
        picking_1.button_validate()

        picking_2 = self.env["stock.picking"].create(
            {
                "location_id": self.location_2.id,
                "location_dest_id": self.location_1.id,
                "picking_type_id": operation_type.id,
            }
        )
        self.env["stock.move"].create(
            {
                "product_id": self.product_B.id,
                "product_uom_qty": 100.000,
                "uom_id": self.product_B.uom_id.id,
                "picking_id": picking_2.id,
                "location_id": self.location_2.id,
                "location_dest_id": self.location_1.id,
            }
        )
        picking_2.action_confirm()
        picking_2.move_ids.quantity = 100.000
        picking_2.button_validate()

    def test_reports(self):
        report = self.env["report.stock.card.report"].create(
            {
                "product_ids": [(6, 0, [self.product_A.id, self.product_B.id])],
                "location_id": self.location_1.id,
            }
        )
        report._compute_results()
        report.print_report("qweb")
        report.print_report("xlsx")

    def test_get_report_html(self):
        report = self.env["report.stock.card.report"].create(
            {
                "product_ids": [(6, 0, [self.product_A.id, self.product_B.id])],
                "location_id": self.location_1.id,
            }
        )
        report._compute_results()
        report.get_html(given_context={"active_id": report.id})

    def test_done_qty_differs_from_demand(self):
        """The report must show done quantities, not the initial demand."""
        operation_type = self.env.ref("stock.picking_type_in")
        picking = self.env["stock.picking"].create(
            {
                "location_id": self.location_2.id,
                "location_dest_id": self.location_1.id,
                "picking_type_id": operation_type.id,
            }
        )
        self.env["stock.move"].create(
            {
                "product_id": self.product_A.id,
                "product_uom_qty": 50.000,
                "uom_id": self.product_A.uom_id.id,
                "picking_id": picking.id,
                "location_id": self.location_2.id,
                "location_dest_id": self.location_1.id,
            }
        )
        picking.action_confirm()
        # Process more than the demand: the move keeps demand 50 but 60 done
        picking.move_ids.quantity = 60.000
        picking.button_validate()
        report = self.env["report.stock.card.report"].create(
            {
                "product_ids": [(6, 0, [self.product_A.id])],
                "location_id": self.location_1.id,
            }
        )
        report._compute_results()
        self.assertEqual(sum(report.results.mapped("product_in")), 110.0)

    def test_include_child_locations(self):
        """Child locations quantities are optional in the report."""
        child_location = self.env["stock.location"].create(
            {"name": "Child Location", "location_id": self.location_1.id}
        )
        move = self.env["stock.move"].create(
            {
                "product_id": self.product_B.id,
                "product_uom_qty": 10.000,
                "uom_id": self.product_B.uom_id.id,
                "location_id": self.location_2.id,
                "location_dest_id": child_location.id,
            }
        )
        move._action_confirm()
        move.quantity = 10.000
        move.picked = True
        move._action_done()
        vals = {
            "product_ids": [(6, 0, [self.product_B.id])],
            "location_id": self.location_1.id,
        }
        report = self.env["report.stock.card.report"].create(vals)
        report._compute_results()
        self.assertEqual(sum(report.results.mapped("product_in")), 110.0)
        report_no_child = self.env["report.stock.card.report"].create(
            dict(vals, include_child_locations=False)
        )
        report_no_child._compute_results()
        self.assertEqual(sum(report_no_child.results.mapped("product_in")), 100.0)

    def test_wizard_date_range(self):
        date_range = self.env["date.range"]
        self.type = self.env["date.range.type"].create(
            {"name": "Month", "company_id": False, "allow_overlap": False}
        )
        dt = date_range.create(
            {
                "name": "FiscalYear",
                "date_start": time.strftime("%Y-%m-01"),
                "date_end": time.strftime("%Y-%m-28"),
                "type_id": self.type.id,
            }
        )
        wizard = self.env["stock.card.report.wizard"].create(
            {
                "date_range_id": dt.id,
                "date_from": time.strftime("%Y-%m-28"),
                "date_to": time.strftime("%Y-%m-01"),
                "product_ids": [(6, 0, [self.product_A.id, self.product_B.id])],
                "location_id": self.location_1.id,
            }
        )
        wizard._onchange_date_range_id()
        today = fields.Date.context_today(wizard)
        self.assertEqual(wizard.date_from, today.replace(day=1))
        self.assertEqual(wizard.date_to, today.replace(day=28))
        wizard._export("qweb-pdf")
        wizard.button_export_html()
        wizard.button_export_pdf()
        wizard.button_export_xlsx()


@tagged("post_install", "-at_install")
class TestStockCardReportView(common.HttpCase):
    def test_view_in_browser(self):
        """The button View opens the report in the web client"""
        product = self.env["product.product"].create(
            {"name": "Product on screen", "is_storable": True}
        )
        wizard = self.env["stock.card.report.wizard"].create(
            {
                "product_ids": [(6, 0, product.ids)],
                "location_id": self.env.ref("stock.stock_location_stock").id,
            }
        )
        action = self.env.ref("stock_card_report.action_report_stock_card_report_html")
        action.context = wizard.button_export_html()["context"]
        self.browser_js(
            f"/odoo/action-{action.id}",
            """
            const page = document.querySelector(".o_stock_card_reports_page");
            if (!page?.textContent.includes("Product on screen")) {
                throw new Error("The report is empty");
            }
            // Print and Export download a file, not a page of the web client
            const types = [];
            const send = XMLHttpRequest.prototype.send;
            XMLHttpRequest.prototype.send = function () {
                this.addEventListener("load", () => {
                    types.push(this.getResponseHeader("Content-Type"));
                    if (types.length === 2) {
                        if (types.some((type) => type.includes("text/html"))) {
                            console.error("Not a file: " + types);
                        } else {
                            console.log("test successful");
                        }
                    }
                });
                return send.apply(this, arguments);
            };
            document.querySelector(".o_stock_card_reports_print").click();
            document.querySelector(".o_stock_card_reports_export").click();
            """,
            ready="!!document.querySelector('.stock_card_reports_page')",
            login="admin",
        )
