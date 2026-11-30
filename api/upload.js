const { put } = require("@vercel/blob");

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Method not allowed" });
  }

  const pin = req.headers["x-pin"];
  if (pin !== "258080") {
    return res.status(401).json({ error: "Ogiltig PIN-kod" });
  }

  try {
    const rawFolder = decodeURIComponent(req.headers["x-folder"] || "Ovrigt");
    const rawFilename = decodeURIComponent(req.headers["x-filename"] || `fil-${Date.now()}.bin`);
    const contentType = req.headers["content-type"] || "application/octet-stream";

    // Sanitize path segments (prevent directory traversal)
    const cleanFolder = rawFolder
      .split("/")
      .map((s) => s.trim().replace(/[^a-zA-Z0-9åäöÅÄÖ _.-]/g, ""))
      .filter((s) => s && s !== "." && s !== "..")
      .join("/");

    const cleanFilename = rawFilename
      .trim()
      .replace(/[^a-zA-Z0-9åäöÅÄÖ _.-]/g, "_");

    if (!cleanFilename) {
      return res.status(400).json({ error: "Ogiltigt filnamn" });
    }

    const chunks = [];
    for await (const chunk of req) {
      chunks.push(chunk);
    }
    const buffer = Buffer.concat(chunks);

    if (buffer.length === 0) {
      return res.status(400).json({ error: "Tom fil" });
    }

    const pathname = `manualer/${cleanFolder ? cleanFolder + "/" : ""}${cleanFilename}`;
    const blob = await put(pathname, buffer, {
      access: "public",
      addRandomSuffix: false,
      allowOverwrite: true,
      contentType,
    });

    return res.status(200).json({
      ok: true,
      url: blob.url,
      pathname: blob.pathname,
      size: buffer.length,
    });
  } catch (err) {
    console.error("Upload error:", err);
    return res.status(500).json({ error: err.message || "Uppladdning misslyckades" });
  }
};

module.exports.config = {
  api: {
    bodyParser: false,
  },
};
