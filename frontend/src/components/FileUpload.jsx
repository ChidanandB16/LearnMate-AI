import { useRef } from "react";
import { FileUp } from "lucide-react";

export default function FileUpload({ onUpload, loading }) {
  const inputRef = useRef(null);

  function handleChange(event) {
    const file = event.target.files?.[0];
    if (file) onUpload(file);
    event.target.value = "";
  }

  return (
    <div className="upload-box">
      <input ref={inputRef} type="file" accept="application/pdf,.pdf" onChange={handleChange} hidden />
      <FileUp size={25} />
      <strong>Upload your study PDF</strong>
      <span>Choose a text-based PDF (up to {import.meta.env.VITE_HOSTED_DEMO ? 4 : 15} MiB)</span>
      <button className="button secondary" disabled={loading} onClick={() => inputRef.current?.click()}>
        {loading ? "Processing PDF..." : "Choose PDF"}
      </button>
    </div>
  );
}
