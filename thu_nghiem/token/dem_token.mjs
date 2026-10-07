// dem_token.mjs - doc JSONL {key, text} tu stdin, ghi JSONL {key, <bo_tach>: so_token, ...} ra stdout.
// Dem token THUAN cua noi dung (khong cong token dac biet <bos>/<eos> va khung chat template).
// Bo tach tu:  o200k  = OpenAI GPT-4o / GPT-5.x        cl100k = OpenAI the he cu (tham khao)
//              qwen3  = Qwen3 (mo hinh mo)              llama3 = Llama 3.1 (mo hinh mo)
//              gemma3 = Gemma 3 (cung bang tu vung SentencePiece 262k voi Gemini -> dung uoc luong Gemini)
// Claude KHONG cong bo bo tach tu -> do bang API count_tokens (thu_nghiem/dem_token_claude.py).
import { createInterface } from "node:readline";
import { getEncoding } from "js-tiktoken";
import { fromPreTrained as qwen3 } from "@lenml/tokenizer-qwen3";
import { fromPreTrained as llama3 } from "@lenml/tokenizer-llama3_1";
import { fromPreTrained as gemma3 } from "@lenml/tokenizer-gemma3";

const T = {
  o200k: (() => { const e = getEncoding("o200k_base"); return (s) => e.encode(s).length; })(),
  cl100k: (() => { const e = getEncoding("cl100k_base"); return (s) => e.encode(s).length; })(),
  qwen3: (() => { const t = qwen3(); return (s) => t.encode(s, { add_special_tokens: false }).length; })(),
  llama3: (() => { const t = llama3(); return (s) => t.encode(s, { add_special_tokens: false }).length; })(),
  gemma3: (() => { const t = gemma3(); return (s) => t.encode(s, { add_special_tokens: false }).length; })(),
};
const rl = createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of rl) {
  if (!line.trim()) continue;
  const { key, text } = JSON.parse(line);
  const out = { key };
  for (const [k, f] of Object.entries(T)) out[k] = f(text);
  process.stdout.write(JSON.stringify(out) + "\n");
}
