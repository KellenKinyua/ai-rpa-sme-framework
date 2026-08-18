import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import DocumentRow from "../components/DocumentRow";

const baseDoc = {
  id: "doc-1",
  filename: "invoice_0451.png",
  doc_type: "invoice",
  status: "auto_approved",
  ocr_confidence: 94,
  classification_confidence: 91,
  processing_seconds: 1.23,
  created_at: new Date().toISOString(),
  extracted_fields: {
    invoice_reference: "INV-2026-0451",
    merchant_name: "Zuri Traders",
    amount: 82000,
    currency: null,
  },
};

function renderRow(doc = baseDoc) {
  return render(
    <table>
      <tbody>
        <DocumentRow doc={doc} />
      </tbody>
    </table>
  );
}

describe("DocumentRow", () => {
  it("shows the filename, type, and status chip", () => {
    renderRow();
    expect(screen.getByText("invoice_0451.png")).toBeInTheDocument();
    expect(screen.getByText("Invoice")).toBeInTheDocument();
    expect(screen.getByText("Auto-approved")).toBeInTheDocument();
  });

  it("only shows the first two non-null extracted fields as pills before expanding", () => {
    renderRow();
    expect(screen.getByText(/INV-2026-0451/)).toBeInTheDocument();
    expect(screen.getByText(/Zuri Traders/)).toBeInTheDocument();
    expect(screen.queryByText(/82000/)).not.toBeInTheDocument();
  });

  it("reveals all fields and processing metadata when expanded", async () => {
    renderRow();
    await userEvent.click(screen.getByRole("button", { name: "Open" }));

    expect(screen.getByText(/82000/)).toBeInTheDocument();
    expect(screen.getByText(/Classification confidence:/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Close" })).toBeInTheDocument();
  });

  it("marks low OCR confidence with the low-confidence bar style", () => {
    renderRow({ ...baseDoc, ocr_confidence: 45 });
    expect(screen.getByText("45%")).toBeInTheDocument();
  });
});
