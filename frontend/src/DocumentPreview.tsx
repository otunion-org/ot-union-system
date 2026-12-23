import { useEffect, useState } from "react";
import { Download, FileImage, FileText, Maximize2, X } from "lucide-react";

type Props = { file: File; onClose: () => void };

export default function DocumentPreview({ file, onClose }: Props) {
  const [url, setUrl] = useState("");
  const isPdf = file.type === "application/pdf";
  const isImage = file.type === "image/png" || file.type === "image/jpeg";

  useEffect(() => {
    const nextUrl = URL.createObjectURL(file);
    setUrl(nextUrl);
    return () => URL.revokeObjectURL(nextUrl);
  }, [file]);

  useEffect(() => {
    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };
    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [onClose]);

  return <div className="doc-preview-backdrop" role="presentation" onMouseDown={(event) => {
    if (event.target === event.currentTarget) onClose();
  }}>
    <section className="doc-preview-dialog" role="dialog" aria-modal="true" aria-label="Баримт бичгийн урьдчилсан үзлэг">
      <header className="doc-preview-header">
        <div className="doc-preview-file-icon">{isPdf ? <FileText size={20}/> : <FileImage size={20}/>}</div>
        <div className="doc-preview-title"><strong>{file.name}</strong><small>{(file.size / 1024 / 1024).toFixed(2)} MB · Төхөөрөмжөөс сонгосон файл</small></div>
        <a className="doc-preview-download" href={url} download={file.name} aria-label="Файл татах"><Download size={18}/></a>
        <button className="doc-preview-close" type="button" onClick={onClose} aria-label="Хаах"><X size={20}/></button>
      </header>
      <div className="doc-preview-canvas">
        {url && isPdf && <iframe title={file.name} src={url} />}
        {url && isImage && <img src={url} alt={file.name}/>}
      </div>
      <footer className="doc-preview-footer"><Maximize2 size={14}/> Гар утас болон компьютер дээр шууд үзэх боломжтой. Энэ файл серверт хадгалагдаагүй.</footer>
    </section>
  </div>;
}
