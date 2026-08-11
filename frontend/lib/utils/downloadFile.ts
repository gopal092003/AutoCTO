export async function downloadFile(
  url: string,
  filename: string
) {
  const response = await fetch(url);

  if (!response.ok) {
    throw new Error("Failed to download file");
  }

  const blob = await response.blob();

  const objectUrl = window.URL.createObjectURL(blob);

  const a = document.createElement("a");

  a.href = objectUrl;
  a.download = filename;

  document.body.appendChild(a);

  a.click();

  a.remove();

  window.URL.revokeObjectURL(objectUrl);
}