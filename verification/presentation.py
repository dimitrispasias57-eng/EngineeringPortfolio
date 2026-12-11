"""Check the published presentation using only the visitor-facing pages and assets."""
import argparse
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright


def check_film(page, context, section_id):
    section = page.locator(section_id)
    film = section.locator("video")
    assert film.get_attribute("preload") == "none"
    assert film.get_attribute("autoplay") is None
    disclosure = section.locator("details").filter(has=page.locator(".transcript"))
    disclosure.locator("summary").focus()
    page.keyboard.press("Enter")
    assert disclosure.get_attribute("open") is not None
    transcript = disclosure.locator(".transcript li").all_text_contents()
    captions = context.request.get(urljoin(page.url, film.locator("track").get_attribute("src")))
    assert captions.ok
    caption_blocks = "\n".join(captions.text().splitlines()).strip().split("\n\n")
    assert caption_blocks[0] == "WEBVTT"
    caption_lines = []
    for block in caption_blocks[1:]:
        interval, *lines = block.splitlines()
        assert "-->" in interval and 1 <= len(lines) <= 2
        assert all(0 < len(line) <= 42 for line in lines)
        caption_lines.extend(lines)
    cue_text = " ".join(caption_lines)
    spoken = " ".join(" ".join(line.split()[1:]) for line in transcript)
    assert cue_text == spoken
    duration = film.evaluate("""async v => {
      v.muted = true;
      v.textTracks[0].mode = 'hidden';
      await v.play();
      await new Promise((ok, fail) => {
        const timeout = setTimeout(() => fail(Error('No playback')), 10000);
        function check() { if (v.currentTime > .1) {
          clearTimeout(timeout); v.removeEventListener('timeupdate', check); ok(); }}
        v.addEventListener('timeupdate', check);
      });
      v.pause(); return v.duration;
    }""")
    timeline = film.evaluate("""v => [...v.textTracks[0].cues].map(c => [c.startTime,c.endTime])""")
    assert timeline and all(b > a for a, b in timeline)
    assert timeline[0][0] == 0 and abs(timeline[-1][1] - duration) < .3
    assert all(timeline[i][0] == timeline[i-1][1] for i in range(1,len(timeline)))
    reading_speeds = film.evaluate("""v => [...v.textTracks[0].cues].map(c =>
      c.text.split(/\\s+/).join(' ').length / (c.endTime - c.startTime))""")
    assert max(reading_speeds) <= 24, "Caption reading speed exceeds the reviewed limit"
    script = disclosure.locator("a[href$='-script.txt']")
    download = context.request.get(urljoin(page.url, script.get_attribute("href")))
    assert download.ok
    assert duration > 0
    assert film.evaluate("v => v.captureStream().getAudioTracks().length") == 1
    script_body = download.text().splitlines()[3:]
    assert " ".join(line.split("  ", 1)[1] for line in script_body if line) == spoken
    check_transport(film)
    print(f"{page.title()} {section_id} | {duration:.1f} s | {len(timeline)} caption cues", flush=True)


def check_transport(film):
    """Seek in both directions, check the selected cue and measure actual playback speed."""
    film.evaluate("""async v => {
      const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
      const seek = async fraction => {
        const target = v.duration * fraction;
        const finished = new Promise((ok, fail) => {
          const timer = setTimeout(() => fail(Error('Seek timed out')), 8000);
          v.addEventListener('seeked', () => { clearTimeout(timer); ok(); }, {once: true});
        });
        v.currentTime = target;
        await finished;
        await wait(100);
        const cue = v.textTracks[0].activeCues[0];
        if (Math.abs(v.currentTime-target) > .15 || !cue ||
            target < cue.startTime-.01 || target > cue.endTime+.01)
          throw Error('Seek target '+target+' reached '+v.currentTime+
            '; active cue '+(cue ? cue.startTime+'–'+cue.endTime : 'missing'));
      };
      for (const point of [.8, .2, 0]) await seek(point);
      for (const rate of [.5, 1, 1.5, 2]) {
        v.playbackRate = rate;
        await v.play();
        const start = v.currentTime, clock = performance.now();
        await wait(900);
        const measured = (v.currentTime-start)/((performance.now()-clock)/1000);
        v.pause();
        if (Math.abs(measured-rate) > .28) throw Error('Playback rate '+rate+' measured '+measured);
        const paused = v.currentTime;
        await wait(120);
        if (Math.abs(v.currentTime-paused) > .02) throw Error('Pause failed');
      }
      v.playbackRate = 1;
    }""")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("--channel")
    args = parser.parse_args()
    base = args.base.rstrip("/") + "/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=args.channel)
        context = browser.new_context()
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        assert page.goto(base).ok
        cards = page.locator("#main .card")
        assert cards.count() == 5
        details = [urljoin(base,c.get_by_role("link", name="Project details").get_attribute("href")) for c in cards.all()]
        assert len(set(details)) == 5
        for url in [base, *details]:
            assert page.goto(url).ok
            assert page.locator("h1").count() == 1
            for width in (1280,390,320):
                page.set_viewport_size({"width":width,"height":810})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (url,width)
            page.set_viewport_size({"width":1280,"height":810})
            page.keyboard.press("Tab")
            assert page.locator(":focus").get_attribute("class") == "skip"
            page.keyboard.press("Enter")
            assert page.url.endswith("#main")
            assert len(page.locator("meta[property='og:image']").get_attribute("content")) > 10
            for src in page.locator("img[src]").evaluate_all("aa => aa.map(x=>x.src)"):
                assert context.request.get(src).ok, src
            if url != base:
                pdf = page.get_by_role("link", name="Download case study (PDF)")
                response = context.request.get(urljoin(url, pdf.get_attribute("href")))
                assert response.ok and response.body().startswith(b"%PDF-")
                assert page.get_by_role("link", name="Open live demo").is_visible()
                beginner_link = page.get_by_role("link", name="Beginner video", exact=False)
                assert beginner_link.get_attribute("href") == "#first-look"
                check_film(page, context, "#first-look")
            check_film(page, context, "#overview" if url == base else "#walkthrough")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
