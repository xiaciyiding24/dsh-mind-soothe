import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { BUNDLED_SKILL_RANK } from "@deepseek-ai/dsh-skill";

export const name = "mind-soothe";
export const inject = ["skills"];

const PROVIDER_NAME = "dsh-mind-soothe";
const INVOCATION = { modelInvocable: true, userInvocable: true };

const DEFINITIONS = [
  {
    name: "mind-soothe",
    description: "心理疏导陪伴师：基于 CBT 认知行为疗法、积极心理学、正念减压（MBSR）、动机式访谈（MI）四大循证框架，叠加哀伤辅导、创伤知情与稳定化技术；情绪状态智能评估（11 类情绪/1-10 强度/10 种认知扭曲/8 类心理需求）、共情式对话引擎（绝不反驳、100% 接纳、6 套场景化兜底话术）、7 阶段话术推演预测、四阶疏导流程（情绪命名→认知重构→行为激活→意义重建）、危机识别与安全转介（自伤/自杀/他伤四级评估，自动提供 12356 心理援助热线）。绝不诊断、不开药、不替代专业治疗。当用户提到压力大、焦虑、失眠、心情不好、想哭、崩溃、撑不住、心累、烦躁、孤独、无助、绝望、没意义、内耗、倦怠、倾诉、树洞、安慰、陪伴、心理疏导时使用。",
  },
];

const CANDIDATES = DEFINITIONS.map((definition) => {
  const url = new URL(`./skills/${definition.name}/SKILL.md`, import.meta.url);
  return {
    ...definition,
    invocation: INVOCATION,
    provider: PROVIDER_NAME,
    source: "bundled",
    resourceBase: {
      kind: "directory",
      path: fileURLToPath(new URL(`./skills/${definition.name}/`, import.meta.url)),
    },
    rank: BUNDLED_SKILL_RANK,
    locator: url,
  };
});

const provider = {
  name: PROVIDER_NAME,
  list: () => Promise.resolve(CANDIDATES),
  async get(candidate) {
    if (!(candidate.locator instanceof URL)) {
      throw new Error("mind-soothe skill locator must be a URL");
    }
    return {
      name: candidate.name,
      description: candidate.description,
      invocation: candidate.invocation,
      provider: candidate.provider,
      source: candidate.source,
      ...(candidate.resourceBase === undefined ? {} : { resourceBase: candidate.resourceBase }),
      content: stripFrontmatter(await readFile(candidate.locator, "utf8")),
    };
  },
};

export function apply(ctx) {
  ctx.skills.registerProvider(() => provider);
}

function stripFrontmatter(value) {
  if (!value.startsWith("---\n")) return value;
  const end = value.indexOf("\n---\n", 4);
  return end === -1 ? value : value.slice(end + 5);
}
