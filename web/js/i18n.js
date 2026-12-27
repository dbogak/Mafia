/** Loads the texts for ?lang=xx, else for the browser's languages, else English. Also sets the page language and direction. */
export async function loadTexts() {
  const chosen = new URLSearchParams(location.search).get("lang");
  const codes = [chosen, ...navigator.languages]
    .map(code => code?.slice(0, 2).toLowerCase())
    .filter(code => /^[a-z]{2}$/.test(code));

  for (const code of new Set([...codes, "en"])) {
    const response = await fetch(`i18n/${code}.json`);
    if (!response.ok) continue; // this language is not translated yet
    const texts = await response.json();
    document.documentElement.lang = code;
    document.documentElement.dir = texts.dir;
    document.title = texts.title;
    return texts;
  }
  throw new Error("No language files found");
}
