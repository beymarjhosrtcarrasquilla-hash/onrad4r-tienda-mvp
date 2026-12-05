#!/usr/bin/env python3
"""Verificación QA automatizada con Playwright (viewport móvil 390x844)
contra el brief Estudio_Mercado_y_Brief_Tienda_Ropa_DTF_Cali_Antigravity."""

import functools
import http.server
import socketserver
import threading
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright

ROOT = Path("/home/antigravity/onrad4r-tienda-mvp")
SCREENSHOTS_DIR = Path("/tmp/qa_screenshots")
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def assert_no_overflow(page, label: str):
    ov = page.evaluate("() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth })")
    assert ov["sw"] <= ov["iw"], f"Horizontal overflow on {label}: scrollWidth={ov['sw']} > innerWidth={ov['iw']}"


def main():
    httpd, port = start_server()
    base_url = f"http://127.0.0.1:{port}/index.html"
    errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 390, "height": 844})
        page = context.new_page()
        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)

        page.goto(base_url, wait_until="networkidle")
        page.evaluate("() => localStorage.clear()")
        page.reload(wait_until="networkidle")

        # 1. Check all catalog images loaded & no overflow
        assert_no_overflow(page, "catalog")
        img_stats = page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('#view-catalog img, #brand-logo'));
            return imgs.map(i => ({ src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0 }));
        }""")
        broken = [x for x in img_stats if not x["ok"]]
        assert not broken, f"Broken images: {broken}"
        print(f"Catalog images OK: {len(img_stats)}")

        # Screenshot 1: Catalog mobile view
        page.screenshot(path=str(SCREENSHOTS_DIR / "qa_01_catalogo.png"))

        # Check edition filters
        page.click('#edition-filters [data-edition="musica"]')
        assert page.locator("#catalog-grid .product-card").count() == 4, "Musica should have 4 items"
        page.click('#edition-filters [data-edition="anime"]')
        assert page.locator("#catalog-grid .product-card").count() == 5, "Anime should have 5 items"
        page.click('#edition-filters [data-edition="all"]')
        assert page.locator("#catalog-grid .product-card").count() == 13, "All should have 13 items"

        # 2. Test Full design pricing + palette updates
        page.click('[data-design-id="naruto-sage"]')
        page.wait_for_selector("#config-modal.open")
        assert_no_overflow(page, "configurator_full")

        expected_full = [
            ("piel_durazno", "$35.000", 6),
            ("basica_190", "$42.000", 23),
            ("oversize_280", "$60.000", 8),
            ("algodon_310", "$75.000", 3),
        ]
        for gid, exp_price, exp_colors in expected_full:
            page.click(f'[data-garment-id="{gid}"]')
            live_price = page.inner_text("#cfg-live-price").strip()
            assert live_price == exp_price, f"Expected {exp_price} for {gid}, got {live_price}"
            if gid == "basica_190":
                page.click("#toggle-all-colors-btn")
                swatch_count = page.locator("#cfg-color-swatches .swatch-btn").count()
                assert swatch_count == exp_colors, f"Expected {exp_colors} swatches for {gid}, got {swatch_count}"
                page.click("#toggle-all-colors-btn")
            else:
                swatch_count = page.locator("#cfg-color-swatches .swatch-btn").count()
                assert swatch_count == exp_colors, f"Expected {exp_colors} swatches for {gid}, got {swatch_count}"

        # Switch to color simulator & pick Verde Botella on Oversize
        page.click('[data-garment-id="oversize_280"]')
        page.click('[data-color-name="Verde Botella"]')
        assert page.locator("#cfg-preview-visual svg.tee-svg").count() == 1, "Color simulator SVG should render"
        page.screenshot(path=str(SCREENSHOTS_DIR / "qa_02_configurador.png"))
        page.evaluate("() => { const b = document.querySelector('#config-modal .sheet-body'); if (b) b.scrollTop = 0; }")
        page.screenshot(path=str(SCREENSHOTS_DIR / "qa_02b_simulador_color.png"))

        # Check Dama cut sizes on Algodon 310g
        page.click('[data-garment-id="algodon_310"]')
        page.click('[data-cut-id="dama"]')
        sizes_310_dama = page.locator("#cfg-size-row .choice-chip").all_inner_texts()
        assert sizes_310_dama == ["S/M", "L/XL"], f"Unexpected 310g Dama sizes: {sizes_310_dama}"

        # Open Size Guide modal and verify exact cm numbers
        page.click("#open-size-guide-btn")
        page.wait_for_selector("#guide-modal.open")
        assert_no_overflow(page, "guide_modal")
        page.click('[data-guide-key="basica_hombre"]')
        txt_hombre = page.inner_text("#guide-content")
        assert "46.5 cm" in txt_hombre and "66.5 cm" in txt_hombre, "Missing Basica Hombre cm specs"
        page.click('[data-guide-key="oversize_280"]')
        txt_ov = page.inner_text("#guide-content")
        assert "53 cm" in txt_ov and "73 cm" in txt_ov, "Missing Oversize cm specs"
        page.click('[data-guide-key="basica_dama"]')
        txt_dama = page.inner_text("#guide-content")
        assert "39 cm" in txt_dama and "56.5 cm" in txt_dama, "Missing Basica Dama cm specs"
        page.screenshot(path=str(SCREENSHOTS_DIR / "qa_03_tallas.png"))
        page.click("#close-guide-btn")

        # Add 1st item (Algodon 310g Dama Full $75.000) -> check Cart 1 item shipping
        page.click("#add-to-cart-btn")
        page.wait_for_selector("#cart-modal.open")
        assert_no_overflow(page, "cart_1_item")
        ship_title_1 = page.inner_text("#cart-ship-title")
        ship_sub_1 = page.inner_text("#cart-ship-sub")
        assert "Envío a cargo del cliente" in ship_title_1, f"Unexpected 1-item shipping title: {ship_title_1}"
        assert "ENVÍO GRATIS" in ship_sub_1, f"Missing upsell prompt: {ship_sub_1}"
        page.click("#close-cart-btn")

        # 3. Test Sencillo design pricing + add 2nd item -> free shipping unlocked!
        page.click('[data-design-id="solo-barras"]')
        page.wait_for_selector("#config-modal.open")
        for gid, exp_price in [
            ("piel_durazno", "$30.000"),
            ("basica_190", "$36.000"),
            ("oversize_280", "$54.000"),
            ("algodon_310", "$68.000"),
        ]:
            page.click(f'[data-garment-id="{gid}"]')
            assert page.inner_text("#cfg-live-price").strip() == exp_price

        page.click('[data-garment-id="oversize_280"]')
        page.click("#add-to-cart-btn")
        page.wait_for_selector("#cart-modal.open")
        assert_no_overflow(page, "cart_2_items")
        ship_title_2 = page.inner_text("#cart-ship-title")
        assert "¡Envío GRATIS en Cali desbloqueado!" in ship_title_2, f"Missing free shipping badge: {ship_title_2}"
        assert page.inner_text("#cart-subtotal-val").strip() == "$129.000", "Expected $75.000 + $54.000 = $129.000"

        wa_href = page.get_attribute("#wa-checkout-btn", "href")
        wa_decoded = unquote(wa_href)
        for token in ["Naruto Sage", "Full (Espalda)", "100% Algodón 310 g", "Sin Ruido, Solo Barras", "Sencillo (Pecho)", "Oversize 280 g", "$129.000", "Envío GRATIS"]:
            assert token in wa_decoded, f"Missing '{token}' in WhatsApp text: {wa_decoded}"
        page.screenshot(path=str(SCREENSHOTS_DIR / "qa_04_carrito_envio_gratis.png"))
        page.click("#close-cart-btn")

        # 4. Verify Prices tab & Kit tab (no overflow & loaded images)
        page.click("#tab-prices")
        assert_no_overflow(page, "prices_view")
        page.screenshot(path=str(SCREENSHOTS_DIR / "qa_05_precios.png"))
        page.click("#tab-kit")
        page.wait_for_function("() => Array.from(document.querySelectorAll('#media-kit-grid img')).every(i => i.complete)")
        assert_no_overflow(page, "kit_view")
        kit_imgs = page.evaluate("""() => Array.from(document.querySelectorAll('#media-kit-grid img')).map(i => ({
            src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0
        }))""")
        broken_kit = [x for x in kit_imgs if not x["ok"]]
        assert not broken_kit, f"Broken media kit images: {broken_kit}"
        page.screenshot(path=str(SCREENSHOTS_DIR / "qa_06_kit.png"))

        assert not errors, f"Console/page errors detected: {errors}"
        print("ALL QA ASSERTIONS PASSED! 0 console errors, 0 broken images, 0 overflow.")
        browser.close()
    httpd.shutdown()


if __name__ == "__main__":
    main()
