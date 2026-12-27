import { loadTexts } from "./i18n.js";
import { playSplash } from "./splash.js";

const texts = await loadTexts();
showVersion();
await playSplash(texts);

async function showVersion() {
  const response = await fetch("/api/app");
  if (response.ok) document.querySelector(".version").textContent = (await response.json()).version;
}
