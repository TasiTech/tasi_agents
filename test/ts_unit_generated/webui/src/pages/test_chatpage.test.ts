import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const SOURCE_FILE = "src/webui/src/pages/ChatPage.tsx";
const EXPECTED_FUNCTIONS = ["ChatPage", "CitationList", "FollowupQuestions", "ImageIcon", "MessageTimeline", "MicIcon", "PaperclipIcon", "PhoneIcon", "ProcessItem", "SendIcon", "StopIcon", "ToolTraceBlock", "agentClassOf", "agentPreferenceKey", "append", "appendTextFragment", "assistantExportTitle", "attachmentsFromExtra", "blobToAsrPcmBytes", "boundaries", "buildAssistantExtra", "buildPayload", "choosePdfSaveHandle", "citationDisplayTitle", "citationDocumentQuery", "citationDownloadUrl", "citationIds", "citationMetadataText", "citationOpenUrl", "citationRenderUrl", "citationTypeLabel", "citationsFromExtra", "clampNumber", "clipboardImages", "collectAnswerHighlightsPrecise", "copyTextToClipboard", "createSessionUuid", "downloadBlob", "downloadBlobAs", "ensurePdfFilename", "escapeHtmlLiteral", "escapeRegExpLiteral", "extractRenderUrls", "findWavDataOffset", "flush", "followupQuestionsFromExtra", "formatBytes", "history", "historyAgentName", "isAbortError", "isAbortLikeError", "isApiSuccess", "isHiddenChatAgent", "isImageFile", "isImagePreview", "isIntermediate", "isUser", "latest", "mergeCitationSources", "mergeRecoveredTurns", "normalizedHistoryText", "numberFromConfig", "oneLineToolText", "openFilePreview", "openGeneratedFiles", "parseCitationChunk", "parseCitationStatus", "parseFollowupQuestionsChunk", "prepare", "processCount", "recordOf", "recoveredHistoryIndex", "renderMessageMarkdown", "reset", "resolveCitationUrl", "resolveHistoryAgent", "restoreDraft", "saveBlobToFileHandle", "sendAudioChunk", "sentenceRangeBeforeMarker", "setTurnFlags", "shouldUseAssistantFallback", "statusCount", "streamedTurnRecords", "stripTrailingCitationMarkers", "textWithHighlight", "toUiMessages", "toolCallArgs", "toolCallName", "toolEventFromToolCall", "turnRecords", "uiMessagesToHistoryRecords", "uuid"];

function readSource(): string {
  const projectRoot = process.env.PROJECT_ROOT;
  if (!projectRoot) {
    throw new Error("Missing env PROJECT_ROOT");
  }
  return readFileSync(resolve(projectRoot, SOURCE_FILE), "utf-8");
}

function extractFunctionNames(source: string): string[] {
  const patterns = [
    /^\s*(?:export\s+default\s+|export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(/gm,
    /^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^=]*?\)\s*=>|[A-Za-z_$][\w$]*\s*=>|function\s*\()/gm,
  ];
  const names = new Set<string>();
  for (const pattern of patterns) {
    let match: RegExpExecArray | null = null;
    while ((match = pattern.exec(source)) !== null) {
      names.add(match[1]);
    }
  }
  return [...names].sort();
}

describe(SOURCE_FILE, () => {
  it("source is readable", () => {
    const source = readSource();
    expect(source.length).toBeGreaterThan(0);
  });

  it("function snapshot matches", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toEqual(EXPECTED_FUNCTIONS);
  });

  it("function exists #0001: ChatPage", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("ChatPage");
  });

  it("function exists #0002: CitationList", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("CitationList");
  });

  it("function exists #0003: FollowupQuestions", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("FollowupQuestions");
  });

  it("function exists #0004: ImageIcon", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("ImageIcon");
  });

  it("function exists #0005: MessageTimeline", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("MessageTimeline");
  });

  it("function exists #0006: MicIcon", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("MicIcon");
  });

  it("function exists #0007: PaperclipIcon", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("PaperclipIcon");
  });

  it("function exists #0008: PhoneIcon", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("PhoneIcon");
  });

  it("function exists #0009: ProcessItem", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("ProcessItem");
  });

  it("function exists #0010: SendIcon", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("SendIcon");
  });

  it("function exists #0011: StopIcon", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("StopIcon");
  });

  it("function exists #0012: ToolTraceBlock", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("ToolTraceBlock");
  });

  it("function exists #0013: agentClassOf", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("agentClassOf");
  });

  it("function exists #0014: append", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("append");
  });

  it("function exists #0015: appendTextFragment", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("appendTextFragment");
  });

  it("function exists #0016: assistantExportTitle", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("assistantExportTitle");
  });

  it("function exists #0017: attachmentsFromExtra", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("attachmentsFromExtra");
  });

  it("function exists #0018: blobToAsrPcmBytes", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("blobToAsrPcmBytes");
  });

  it("function exists #0019: boundaries", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("boundaries");
  });

  it("function exists #0020: buildAssistantExtra", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("buildAssistantExtra");
  });

  it("function exists #0021: buildPayload", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("buildPayload");
  });

  it("function exists #0022: choosePdfSaveHandle", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("choosePdfSaveHandle");
  });

  it("function exists #0023: citationDisplayTitle", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationDisplayTitle");
  });

  it("function exists #0024: citationDocumentQuery", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationDocumentQuery");
  });

  it("function exists #0025: citationDownloadUrl", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationDownloadUrl");
  });

  it("function exists #0026: citationIds", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationIds");
  });

  it("function exists #0027: citationMetadataText", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationMetadataText");
  });

  it("function exists #0028: citationOpenUrl", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationOpenUrl");
  });

  it("function exists #0029: citationRenderUrl", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationRenderUrl");
  });

  it("function exists #0030: citationTypeLabel", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationTypeLabel");
  });

  it("function exists #0031: citationsFromExtra", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("citationsFromExtra");
  });

  it("function exists #0032: clampNumber", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("clampNumber");
  });

  it("function exists #0033: clipboardImages", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("clipboardImages");
  });

  it("function exists #0034: collectAnswerHighlightsPrecise", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("collectAnswerHighlightsPrecise");
  });

  it("function exists #0035: copyTextToClipboard", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("copyTextToClipboard");
  });

  it("function exists #0036: createSessionUuid", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("createSessionUuid");
  });

  it("function exists #0037: downloadBlob", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("downloadBlob");
  });

  it("function exists #0038: downloadBlobAs", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("downloadBlobAs");
  });

  it("function exists #0039: ensurePdfFilename", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("ensurePdfFilename");
  });

  it("function exists #0040: escapeHtmlLiteral", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("escapeHtmlLiteral");
  });

  it("function exists #0041: escapeRegExpLiteral", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("escapeRegExpLiteral");
  });

  it("function exists #0042: extractRenderUrls", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("extractRenderUrls");
  });

  it("function exists #0043: findWavDataOffset", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("findWavDataOffset");
  });

  it("function exists #0044: flush", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("flush");
  });

  it("function exists #0045: followupQuestionsFromExtra", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("followupQuestionsFromExtra");
  });

  it("function exists #0046: formatBytes", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("formatBytes");
  });

  it("function exists #0047: history", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("history");
  });

  it("function exists #0048: historyAgentName", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("historyAgentName");
  });

  it("function exists #0049: isAbortError", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isAbortError");
  });

  it("function exists #0050: isAbortLikeError", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isAbortLikeError");
  });

  it("function exists #0051: isApiSuccess", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isApiSuccess");
  });

  it("function exists #0052: isHiddenChatAgent", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isHiddenChatAgent");
  });

  it("function exists #0053: isImageFile", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isImageFile");
  });

  it("function exists #0054: isImagePreview", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isImagePreview");
  });

  it("function exists #0055: isIntermediate", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isIntermediate");
  });

  it("function exists #0056: isUser", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("isUser");
  });

  it("function exists #0057: latest", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("latest");
  });

  it("function exists #0058: mergeCitationSources", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("mergeCitationSources");
  });

  it("function exists #0059: mergeRecoveredTurns", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("mergeRecoveredTurns");
  });

  it("function exists #0060: normalizedHistoryText", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("normalizedHistoryText");
  });

  it("function exists #0061: numberFromConfig", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("numberFromConfig");
  });

  it("function exists #0062: oneLineToolText", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("oneLineToolText");
  });

  it("function exists #0063: openFilePreview", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("openFilePreview");
  });

  it("function exists #0064: openGeneratedFiles", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("openGeneratedFiles");
  });

  it("function exists #0065: parseCitationChunk", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("parseCitationChunk");
  });

  it("function exists #0066: parseCitationStatus", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("parseCitationStatus");
  });

  it("function exists #0067: parseFollowupQuestionsChunk", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("parseFollowupQuestionsChunk");
  });

  it("function exists #0068: prepare", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("prepare");
  });

  it("function exists #0069: processCount", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("processCount");
  });

  it("function exists #0070: recordOf", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("recordOf");
  });

  it("function exists #0071: recoveredHistoryIndex", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("recoveredHistoryIndex");
  });

  it("function exists #0072: renderMessageMarkdown", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("renderMessageMarkdown");
  });

  it("function exists #0073: reset", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("reset");
  });

  it("function exists #0074: resolveCitationUrl", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("resolveCitationUrl");
  });

  it("function exists #0075: resolveHistoryAgent", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("resolveHistoryAgent");
  });

  it("function exists #0076: restoreDraft", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("restoreDraft");
  });

  it("function exists #0077: saveBlobToFileHandle", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("saveBlobToFileHandle");
  });

  it("function exists #0078: sendAudioChunk", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("sendAudioChunk");
  });

  it("function exists #0079: sentenceRangeBeforeMarker", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("sentenceRangeBeforeMarker");
  });

  it("function exists #0080: setTurnFlags", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("setTurnFlags");
  });

  it("function exists #0081: shouldUseAssistantFallback", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("shouldUseAssistantFallback");
  });

  it("function exists #0082: statusCount", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("statusCount");
  });

  it("function exists #0083: streamedTurnRecords", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("streamedTurnRecords");
  });

  it("function exists #0084: stripTrailingCitationMarkers", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("stripTrailingCitationMarkers");
  });

  it("function exists #0085: textWithHighlight", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("textWithHighlight");
  });

  it("function exists #0086: toUiMessages", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("toUiMessages");
  });

  it("function exists #0087: toolCallArgs", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("toolCallArgs");
  });

  it("function exists #0088: toolCallName", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("toolCallName");
  });

  it("function exists #0089: toolEventFromToolCall", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("toolEventFromToolCall");
  });

  it("function exists #0090: turnRecords", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("turnRecords");
  });

  it("function exists #0091: uiMessagesToHistoryRecords", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("uiMessagesToHistoryRecords");
  });

  it("function exists #0092: uuid", () => {
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("uuid");
  });
});
