import { drawCity } from "./city.js";

const ASLEEP_MS = 3200;
const AWAKE_MS = 3900;
const LONGEST_LOAD_MS = 4000;

/** Plays the intro: the city falls asleep, the mafia wakes up, the title appears. Resolves once the title is on screen. */
export async function playSplash(texts) {
  const page = document.documentElement;
  const caption = document.querySelector(".caption");
  const skip = document.querySelector(".skip");
  document.querySelector(".plate-text").textContent = texts.title;
  skip.textContent = texts.splash.skip;

  const pictures = [...document.querySelectorAll(".figure")].map(picture => picture.decode().catch(() => {}));
  await Promise.race([Promise.all(pictures), wait(LONGEST_LOAD_MS)]);

  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  drawCity(document.querySelector(".city"), { still });

  if (!still) {
    const skipped = whenSkipped(skip);
    const say = text => {
      caption.classList.remove("shown");
      caption.textContent = text;
      requestAnimationFrame(() => requestAnimationFrame(() => caption.classList.add("shown")));
    };

    page.dataset.stage = "asleep";
    say(texts.splash.asleep);
    if (!await Promise.race([skipped, wait(ASLEEP_MS)])) {
      page.dataset.stage = "awake";
      say(texts.splash.awake);
      await Promise.race([skipped, wait(AWAKE_MS)]);
    }
  }

  page.dataset.stage = "title";
  caption.textContent = "";
}

const wait = ms => new Promise(resolve => setTimeout(resolve, ms, false));

/** Resolves to true on the first click, tap, Escape, Enter or Space. */
function whenSkipped(button) {
  return new Promise(resolve => {
    const listening = new AbortController();
    const finish = () => { listening.abort(); resolve(true); };
    addEventListener("click", finish, listening);
    addEventListener("keydown", event => {
      if (["Escape", "Enter", " "].includes(event.key)) finish();
    }, listening);
    button.focus({ preventScroll: true, focusVisible: false });
  });
}
