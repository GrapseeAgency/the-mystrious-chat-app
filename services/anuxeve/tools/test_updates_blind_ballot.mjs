import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { test } from "node:test";

const html = readFileSync(new URL("updates_blind_ballot.html", import.meta.url), "utf8");
const script = html.split("<script>")[1].split("</script>")[0];

class Element {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.textContent = "";
    this.value = "";
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  focus() {}
  click() { this.onclick?.(); }
}

function mount() {
  const post = "</script><img onerror=alert(1)>";
  const card = { text: post, attribution: "Public example" };
  const packet = { cases: [
    { case: "one", intent: "Read one", A: ["x"], B: ["x"], cards: { x: card } },
    { case: "two", intent: "Read two", A: ["y"], B: ["y"], cards: { y: card } },
  ] };
  const packet_sha256 = "e".repeat(64);
  const ids = Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(([, id]) => [id, new Element(id)]));
  ids["review-data"].textContent = JSON.stringify({ packet, packet_sha256 });
  let download;
  runInNewContext(script, {
    document: {
      getElementById: name => ids[name],
      createElement: tag => new Element(tag),
      createTextNode: text => text,
    },
    Blob,
    URL: { createObjectURL(blob) { download = blob; return "blob:test"; }, revokeObjectURL() {} },
    setTimeout(fn) { fn(); },
  });
  return { ids, packet_sha256, download: async () => JSON.parse(await download.text()) };
}

test("answers stay blind and the completed download matches the scoring contract", async () => {
  const { ids, packet_sha256, download } = mount();
  const select = value => ids.choices.children.find(label => label.children[0]?.value === value).children[0].onchange();
  assert.equal(ids.complete.disabled, true);
  ids.code.value = "assigned_a";
  ids.code.oninput();
  select("A");
  assert.equal(ids.complete.disabled, true);
  ids.draft.click();
  assert.deepEqual(await download(), { packet_sha256, reviewer_code: "assigned_a", choices: { one: "A", two: null } });
  ids.next.click();
  select("neither");
  assert.equal(ids.complete.disabled, false);
  ids.complete.click();
  assert.deepEqual(await download(), { packet_sha256, reviewer_code: "assigned_a", choices: { one: "A", two: "neither" } });
  assert.equal(ids.feeds.children[0].children[1].children[0].textContent, "</script><img onerror=alert(1)>");
});

test("a draft from another packet or reviewer cannot replace answers", async () => {
  const { ids, packet_sha256 } = mount();
  async function load(data) {
    await ids.resume.onchange({target:{ files:[{size:100,text:async()=>JSON.stringify(data)}] }});
  }
  ids.code.value = "assigned_a";
  await load({packet_sha256,reviewer_code:"assigned_b",choices:{one:"A",two:"B"}});
  assert.match(ids.status.textContent,/does not match/);
  await load({packet_sha256:"f".repeat(64),reviewer_code:"assigned_a",choices:{one:"A",two:"B"}});
  assert.match(ids.status.textContent,/does not match/);
  await load({packet_sha256,reviewer_code:"assigned_a",choices:{one:"A",two:null}});
  assert.equal(ids.status.textContent,"Draft restored.");
  assert.match(ids.progress.textContent,/1 answered/);
});
