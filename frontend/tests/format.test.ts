import { describe, expect, it } from "vitest";
import { isTerminal, mmss, stepStates } from "@/lib/format";

describe("mmss", () => {
  it("formats seconds", () => {
    expect(mmss(0)).toBe("0:00");
    expect(mmss(78.4)).toBe("1:18");
    expect(mmss(null)).toBe("0:00");
  });
});

describe("stepStates", () => {
  it("marks earlier steps done and current active", () => {
    expect(stepStates("EXTRACTING_FRAMES")).toEqual(["done", "done", "active", "pending"]);
  });
  it("all done when finished", () => {
    expect(stepStates("DONE")).toEqual(["done", "done", "done", "done"]);
  });
  it("shows failure at the step that failed", () => {
    expect(stepStates("FAILED", "TRANSCRIBING")).toEqual(["done", "failed", "pending", "pending"]);
  });
  it("terminal statuses", () => {
    expect(isTerminal("DONE") && isTerminal("FAILED")).toBe(true);
    expect(isTerminal("TRANSCRIBING")).toBe(false);
  });
});
