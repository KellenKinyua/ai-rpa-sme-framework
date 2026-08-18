import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../api/client";

describe("api client", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("fetches the dashboard from the correct endpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ kpis: [] }),
    });
    global.fetch = fetchMock;

    const result = await api.getDashboard();

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/dashboard"),
      expect.objectContaining({ headers: { "Content-Type": "application/json" } })
    );
    expect(result).toEqual({ kpis: [] });
  });

  it("sends multipart form data for uploads without a JSON content-type header", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ id: "abc123" }),
    });
    global.fetch = fetchMock;

    const file = new File(["hello"], "invoice.png", { type: "image/png" });
    await api.uploadDocument(file);

    const [, options] = fetchMock.mock.calls[0];
    expect(options.method).toBe("POST");
    expect(options.body).toBeInstanceOf(FormData);
    expect(options.headers).toBeUndefined();
  });

  it("throws with the server-provided detail message on a non-ok response", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 404,
      statusText: "Not Found",
      json: async () => ({ detail: "Document not found" }),
    });

    await expect(api.getDocument("missing-id")).rejects.toThrow("Document not found");
  });

  it("posts a JSON body when resolving a reconciliation exception", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ status: "posted" }),
    });
    global.fetch = fetchMock;

    await api.resolveReconciliation("doc-1", { status: "posted", actor: "ops.tester" });

    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toContain("/api/reconciliation/doc-1/resolve");
    expect(options.method).toBe("POST");
    expect(JSON.parse(options.body)).toEqual({ status: "posted", actor: "ops.tester" });
  });
});
