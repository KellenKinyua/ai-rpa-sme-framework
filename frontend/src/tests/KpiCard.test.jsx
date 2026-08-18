import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import KpiCard from "../components/KpiCard";

describe("KpiCard", () => {
  it("renders label, value, unit, and delta text", () => {
    render(
      <KpiCard
        label="Avg. turnaround"
        value={1.7}
        unit="min"
        delta_label="↓ 94% vs. manual (27 min)"
        delta_direction="good"
      />
    );
    expect(screen.getByText("Avg. turnaround")).toBeInTheDocument();
    expect(screen.getByText("1.7")).toBeInTheDocument();
    expect(screen.getByText("min")).toBeInTheDocument();
    expect(screen.getByText("↓ 94% vs. manual (27 min)")).toHaveClass("kpi-delta", "good");
  });

  it("applies the warn class when delta_direction is warn", () => {
    render(<KpiCard label="Staff hours" value={40} unit="hrs" delta_label="redeployed" delta_direction="warn" />);
    expect(screen.getByText("redeployed")).toHaveClass("warn");
  });
});
