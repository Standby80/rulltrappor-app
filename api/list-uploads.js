const { list } = require("@vercel/blob");

module.exports = async function handler(req, res) {
  if (req.method !== "GET") {
    return res.status(405).json({ error: "Method not allowed" });
  }

  try {
    const allBlobs = [];
    let cursor;
    do {
      const page = await list({ prefix: "manualer/", limit: 1000, cursor });
      for (const b of page.blobs) {
        allBlobs.push({
          pathname: b.pathname,
          url: b.url,
          size: b.size,
          uploadedAt: b.uploadedAt,
        });
      }
      cursor = page.hasMore ? page.cursor : undefined;
    } while (cursor);

    res.setHeader("Cache-Control", "no-store");
    return res.status(200).json({ blobs: allBlobs });
  } catch (err) {
    console.error("List uploads error:", err);
    return res.status(500).json({ error: err.message || "Kunde inte hämta filer" });
  }
};
