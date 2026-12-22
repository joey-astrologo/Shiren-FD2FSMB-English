#!/usr/bin/env python3
"""Smoke-test the static wiki with local Chrome and Playwright, without a network."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "wiki-checks"


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda request: errors.append(request.url))
    page.set_default_timeout(4000)
    base = (ROOT / "docs/index.html").as_uri()
    page.goto(base)
    assert not errors, errors
    page.locator("#start").wait_for()
    assert page.evaluate("""() => Object.keys(routes).length===10 &&
        Object.keys(guide.floors).every(name=>routes[name]) &&
        guide.traps.every(name=>hazards[name]) &&
        Object.keys(hazards).length===guide.traps.length &&
        document.querySelectorAll('#extras dt').length===25 &&
        document.querySelectorAll('[data-sign] svg').length===document.querySelectorAll('[data-sign]').length &&
        !document.body.textContent.includes('undefined')""")
    assert page.evaluate("""() => [...document.querySelectorAll('a[href^="#"]')].every(a=>{
        const [id,section]=a.hash.slice(1).split('/').map(decodeURIComponent);
        const parent=document.getElementById(id);
        return parent && (!section?.startsWith('@') ||
                           parent.contains(document.getElementById(section.slice(1))));
    })""")
    assert page.locator("nav a").count() == 13
    page.screenshot(path=OUT / f"start-{width}.png")
    if width <= 960:
        page.click("#toggle")
        page.click('nav a[href="#items"]')
        page.locator("#items").wait_for()
        assert not page.is_visible("nav")
    for chapter in page.locator("nav a").evaluate_all("links => links.map(a=>a.hash)"):
        page.goto(base+chapter)
        page.locator(chapter).wait_for()
        assert page.locator("main>section:visible").count() == 1, chapter
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, chapter)
        if chapter in ("#items","#routes","#floors"):
            page.screenshot(path=OUT / f"{chapter[1:]}-{width}.png")
    page.goto(base+"#routes")
    assert page.locator("#route-list article").count() == 10
    assert page.locator('#route-list a[href="#routes/@cart"]').count() == 6
    for query, anchor, detail in (("Gakeppuchi", "naoki", "Toshio"),
                                  ("Unbreakable Pot", "gaibara", "Fusion Pot"),
                                  ("Gara", "cart", "No-Pickup Cave")):
        page.fill("#query",query)
        page.click(f'#results a[href="#routes/@{anchor}"]')
        page.locator("#"+anchor).wait_for()
        assert detail in page.locator("#"+anchor+" + *").inner_text() or (
            anchor == "cart" and detail in page.locator("#cart + p + p").inner_text())
    warnings = page.locator("#route-list aside").all_text_contents()
    for npc,warning in zip(("Naoki","Gaibara"),warnings,strict=True):
        assert "Leave one bag slot free" in warning and npc in warning
    page.fill("#query", "Naoki")
    page.click('#results a[href="#routes/@dungeon-2"]')
    page.locator("#dungeon-2").wait_for()
    top = page.locator("#dungeon-2").bounding_box()["y"]
    assert page.locator("header").bounding_box()["height"] <= top < 240, top
    page.click('#route-list a:text-is("Food God Shrine")')
    page.locator("#floors").wait_for()
    assert page.input_value("#dungeon") == "Food God Shrine"
    page.fill("#floor","120")
    page.press("#floor","Enter")
    page.locator('#floor-list h2:has-text("99F")').wait_for()
    assert page.is_disabled("#next")
    page.click("#prev")
    page.locator('#floor-list h2:has-text("98F")').wait_for()
    name = page.locator("#floor-list a").first.inner_text()
    page.locator("#floor-list a").first.click()
    page.locator("#monsters").wait_for()
    assert name in page.inner_text("#bestiary tbody")
    page.go_back()
    page.locator('#floor-list h2:has-text("98F")').wait_for()
    page.goto(base+"#tactics/Chicken%20(companion)")
    page.locator("#family-notes a:text-is('Chicken (companion)')").click()
    page.locator("#monsters").wait_for()
    assert page.locator("#bestiary tbody tr").count() == 4
    page.goto(base+"#hazards/Blind%20Trap")
    page.locator("#hazards").wait_for()
    assert "25 turns" in page.inner_text("#traps tbody")
    assert page.locator("#houses tbody tr").count()==8
    for query, label, panel in [
        ("Blind Trap","Blind Trap","traps"), ("Thief House","Thief House","houses"),
        ("MHouse","Monster House Scroll","spellbook"), ("Dragon Killer","Dragon Killer","inventory"),
        ("Dragon Killer","Dragon Killer + Dragon Shield","pairs"),
        ("Guard Dog Meat","Guard Dog Meat","meat"),
    ]:
        page.fill("#query",query)
        page.locator("#results a").filter(has=page.get_by_text(label, exact=True)).filter(
            has=page.locator("small",has_text={"traps":"Houses","houses":"Houses","spellbook":"Blank Scrolls",
                                                "inventory":"Items","pairs":"Resonance","meat":"Monsters"}[panel])).first.click()
        page.locator("#"+panel+" tbody tr").first.wait_for()
        assert page.input_value("#"+panel+" input"), panel
        assert "No matches" not in page.inner_text("#"+panel+" tbody"), label
    assert page.locator("#meat tbody tr").count()==1
    assert page.locator("#bestiary tbody tr").count()==252
    page.goto(base+"#items/Katana")
    page.locator("#inventory").wait_for()
    assert "+80 per step" in page.locator("#inventory tr").nth(1).inner_text()
    page.screenshot(path=OUT / f"katana-{width}.png")
    page.fill("#inventory input","New Test")
    assert page.locator("#inventory tbody tr").count()==10
    page.goto(base+"#items")
    page.fill("#inventory input","5,000")
    assert "Revival Herb" in page.inner_text("#inventory tbody")
    page.select_option("#inventory select",label="Herb")
    assert "Sword" not in page.locator("#inventory tbody td:nth-child(2)").all_text_contents()
    page.fill("#query","<img src=x onerror=alert(1)>")
    assert "No matches" in page.inner_text("#results")
    page.press("#query","Escape")
    page.locator("#items").wait_for()
    page.goto(base+"#floors/%E0%A4")
    page.locator("#start").wait_for()
    assert not errors, errors
    page.close()
    print(f"PASS  {width}px  all chapters, layout, search, filters and floor links",flush=True)


def check_pages_path(browser):
    """Serve the public files from memory at the project path, with no live requests."""
    base = "https://joey-astrologo.github.io/Shiren-FD2FSMB-English/"
    assets = {base + name: ROOT / "docs" / (name or "index.html")
              for name in ("", "wiki.css", "data.js", "wiki.js")}
    page = browser.new_page()
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def local_response(route):
        url = route.request.url.split("#")[0]
        if url in assets:
            route.fulfill(path=assets[url])
        else:
            errors.append(url)
            route.abort()

    page.route("**/*", local_response)
    for fragment, selector, expected in (
        ("routes/@dungeon-2", "#dungeon-2", "Naoki"),
        ("items/Katana", "#inventory tbody", "+80 per step"),
        ("monsters/Guard%20Dog%20Meat/meat", "#meat tbody", "Guard Dog Meat"),
    ):
        page.goto(base + "#" + fragment)
        page.reload()
        assert not errors, errors
        page.locator(selector).wait_for()
        assert expected in page.inner_text(selector), fragment
        assert page.evaluate("getComputedStyle(document.querySelector('header')).position === 'sticky'")
    assert not errors, errors
    page.close()
    print("PASS  GitHub Pages project path and bookmarked sections (offline)")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        check_pages_path(browser)
        for width in (1440,390,768,320):
            check(browser,width)
        browser.close()
