import { useMemo, useState } from "react";
import { Button } from "antd";
import { CopyOutlined } from "@ant-design/icons";
import hljs from "highlight.js/lib/common";
import powershell from "highlight.js/lib/languages/powershell";
import type { TranslateFn } from "../types";
import { copyChatText } from "../utils/webChat";

hljs.registerLanguage("powershell", powershell);

export default function CodeFilePreview({ content, language, tr }: {
  content: string; language: string; tr: TranslateFn;
}): JSX.Element {
  const [copyStatus, setCopyStatus] = useState<"copied" | "failed">();
  const highlighted = useMemo(() => content.length <= 160_000 && hljs.getLanguage(language)
    ? hljs.highlight(content, { language, ignoreIllegals: true }).value
    : undefined, [content, language]);
  return <div className="file-code-preview">
    <div className="file-preview-toolbar">
      <span>{language}</span>
      <Button size="small" icon={<CopyOutlined />} onClick={async () => {
        try {
          await copyChatText(content);
          setCopyStatus("copied");
        } catch {
          setCopyStatus("failed");
        }
      }}>{copyStatus === "copied" ? tr("Copied", "已复制") : tr("Copy code", "复制代码")}</Button>
      {copyStatus === "failed" && <span role="status">{tr("Select the code to copy it.", "请选中代码后复制。")}</span>}
    </div>
    <pre className="generated-file-text">{highlighted
      ? <code dangerouslySetInnerHTML={{ __html: highlighted }} />
      : <code>{content}</code>}</pre>
  </div>;
}
