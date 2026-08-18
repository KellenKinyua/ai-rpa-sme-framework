import { describe, expect, it } from "vitest";
import { statusMeta } from "../statusMeta";

describe("statusMeta", () => {
  it("maps auto_approved to the ok chip", () => {
    expect(statusMeta("auto_approved")).toEqual({ className: "ok", label: "Auto-approved" });
  });

  it("maps needs_review to the review chip", () => {
    expect(statusMeta("needs_review")).toEqual({ className: "review", label: "Needs review" });
  });

  it("maps blocked to the err chip", () => {
    expect(statusMeta("blocked")).toEqual({ className: "err", label: "Blocked" });
  });

  it("falls back to a proc chip with the raw status for unknown values", () => {
    expect(statusMeta("something_else")).toEqual({ className: "proc", label: "something_else" });
  });
});
