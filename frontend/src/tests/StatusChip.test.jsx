import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import StatusChip from "../components/StatusChip";

describe("StatusChip", () => {
  it("renders the human label for a known status", () => {
    render(<StatusChip status="auto_approved" />);
    expect(screen.getByText("Auto-approved")).toBeInTheDocument();
  });

  it("applies the semantic class for a warning status", () => {
    render(<StatusChip status="needs_review" />);
    expect(screen.getByText("Needs review")).toHaveClass("chip", "review");
  });

  it("applies the semantic class for a critical status", () => {
    render(<StatusChip status="blocked" />);
    expect(screen.getByText("Blocked")).toHaveClass("chip", "err");
  });
});
