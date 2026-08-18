import { describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import Dashboard from "../pages/Dashboard";
import { api } from "../api/client";

vi.mock("../api/client", () => ({
  api: {
    getDashboard: vi.fn(),
  },
}));

const sampleDashboard = {
  kpis: [
    { label: "Avg. turnaround", value: 1.7, unit: "min", delta_label: "↓ 94%", delta_direction: "good" },
    { label: "Automation rate", value: 79, unit: "%", delta_label: "79 of 100", delta_direction: "good" },
  ],
  workflow_comparison: [
    { label: "Invoice reconciliation", manual_minutes: 22, automated_minutes: 2.2, reduction_pct: 90 },
  ],
  exception_queue: [
    { document_id: "d1", reference: "INV-2026-0431", summary: "No settlement found", status: "blocked" },
  ],
  pipeline_steps: [{ n: "01", title: "Upload", detail: "PDF / image" }],
};

describe("Dashboard page", () => {
  it("shows a loading state before data arrives", () => {
    api.getDashboard.mockReturnValue(new Promise(() => {}));
    render(<Dashboard />);
    expect(screen.getByText("Loading dashboard…")).toBeInTheDocument();
  });

  it("renders KPIs, comparisons, and the exception queue once loaded", async () => {
    api.getDashboard.mockResolvedValue(sampleDashboard);
    render(<Dashboard />);

    await waitFor(() => expect(screen.getByText("Avg. turnaround")).toBeInTheDocument());
    expect(screen.getByText("Automation rate")).toBeInTheDocument();
    expect(screen.getByText("Invoice reconciliation")).toBeInTheDocument();
    expect(screen.getByText("INV-2026-0431")).toBeInTheDocument();
  });

  it("shows an error banner if the dashboard request fails", async () => {
    api.getDashboard.mockRejectedValue(new Error("network down"));
    render(<Dashboard />);

    await waitFor(() => expect(screen.getByText(/Could not load dashboard/)).toBeInTheDocument());
    expect(screen.getByText(/network down/)).toBeInTheDocument();
  });
});
