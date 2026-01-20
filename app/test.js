(async () => {
  const res = await fetch("http://127.0.0.1:8000/chat/stream", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Accept": "text/event-stream"
    },
    body: JSON.stringify({
      message: "Hello streaming test",
      history: []
    })
  });

  const decoder = new TextDecoder();
  let buffer = "";

  for await (const chunk of res.body) {
    buffer += decoder.decode(chunk, { stream: true });

    const parts = buffer.split("\n\n");
    buffer = parts.pop();

    for (const part of parts) {
      if (part.startsWith("data: ")) {
        const data = part.replace("data: ", "");
        if (data === "[DONE]") {
          console.log("\n--- STREAM END ---");
          process.exit(0);
        }
        process.stdout.write(data);
      }
    }
  }
})();
