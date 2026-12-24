const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const ts = require('../src/webui/node_modules/typescript');
const React = require('../src/webui/node_modules/react');
const { renderToStaticMarkup } = require('../src/webui/node_modules/react-dom/server');

const source = fs.readFileSync(path.join(__dirname, '../src/webui/src/pages/ChatPage.tsx'), 'utf8');
const ast = ts.createSourceFile('ChatPage.tsx', source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
const names = [
  'ProcessItem', 'ToolTraceBlock',
  'oneLineToolText', 'stringifyToolValue', 'normalizeReasoningStreamChunk',
  'toolEventsFromIntermediateChunk', 'mergeStreamingToolEvents', 'isToolFailureText',
  'isReasoningDataType', 'toUiMessages', 'toolEventFromToolCall', 'toolCallName', 'toolCallArgs',
  'recordOf', 'uuid', 'uiMessagesToHistoryRecords', 'shouldUseAssistantFallback',
  'latestAssistantFinalText', 'normalizedHistoryText',
  'citationTypeLabel', 'mergeCitationSources', 'citationsFromExtra', 'parseCitationChunk', 'CitationList',
  'resolveCitationUrl', 'citationRenderUrl', 'citationMetadataText', 'citationDisplayTitle', 'citationDocumentQuery', 'citationOpenUrl', 'citationDownloadUrl',
  'appendTextFragment', 'collectAnswerHighlightsPrecise', 'escapeRegExpLiteral', 'sentenceRangeBeforeMarker',
  'stripTrailingCitationMarkers', 'textWithHighlight',
  'historyAgentName', 'resolveHistoryAgent',
  'parseCitationStatus',
];
const functions = ast.statements
  .filter((node) => ts.isFunctionDeclaration(node) && names.includes(node.name?.text))
  .map((node) => node.getText(ast)).join('\n');
const code = ts.transpile(functions, { target: ts.ScriptTarget.ES2020, jsx: ts.JsxEmit.React });
const { ToolTraceBlock, parse, merge, history, snapshot, useFallback, CitationList, parseCitations, mergeCitations, historyAgent, resolveAgent, parseStatus } = new Function('React', `${code}
return { ToolTraceBlock, parse: toolEventsFromIntermediateChunk, merge: mergeStreamingToolEvents,
history: toUiMessages, snapshot: uiMessagesToHistoryRecords, useFallback: shouldUseAssistantFallback,
CitationList, parseCitations: parseCitationChunk, mergeCitations: mergeCitationSources,
historyAgent: historyAgentName, resolveAgent: resolveHistoryAgent, parseStatus: parseCitationStatus };`)(React);
const tr = (en) => en;

const reasoning = renderToStaticMarkup(React.createElement(ToolTraceBlock, { events: [...parse('First thought', 'reasoning_content'), ...parse('Second thought', 'reasoning_content')], tr }));
assert.equal((reasoning.match(/<details\b/g) || []).length, 2);
assert.ok(reasoning.startsWith('<section'));
assert.ok(!/<details[^>]*\bopen(?:=|\s|>)/.test(reasoning));

const call = parse('Executing tool: search\nArguments:\n{"query":"test"}', 'tool_call');
const events = merge(call, parse('Tool result:\nError: failed to search', 'tool_result'));
events.push(...parse('[workflow] node started', 'workflow_status'));
events.push(...parse('workflow answer', 'workflow_output'));
events.push(...parse('{"name":"lookup"}', 'realtime_function_call'));
const tools = renderToStaticMarkup(React.createElement(ToolTraceBlock, { events, tr }));
for (const heading of ['Tool call', 'Tool result', 'Workflow status', 'Workflow output', 'Realtime function call']) {
  assert.ok(tools.includes(`>${heading}</span>`), heading);
}
assert.equal((tools.match(/<details\b/g) || []).length, 5);
assert.ok(!/<details[^>]*\bopen(?:=|\s|>)/.test(tools), 'Every item, including failures, starts collapsed');
const cards = tools.split('<details');
assert.ok(cards[1].includes('query'));
assert.ok(!cards[1].includes('failed to search'), 'Tool results must not appear inside tool calls');
assert.ok(cards[2].includes('failed to search'));
assert.ok(!cards[2].includes('query'), 'Tool arguments must not appear inside tool results');

let timeline = [];
const chunks = [
  ['reasoning_content', 'Before'], ['reasoning_content', ' '], ['reasoning_content', 'search'],
  ['tool_call', 'Executing tool: search\nArguments:\n{}'],
  ['tool_result', 'Tool result:\nfound'], ['reasoning_content', 'After search'],
  ['tool_call', 'Executing tool: read\nArguments:\n{}'], ['tool_result', 'Tool result:\nread answer'],
];
for (const [type, text] of chunks) timeline = merge(timeline, parse(text, type));
assert.deepEqual(timeline.map(e => e.dataType), ['reasoning_content', 'tool_call', 'tool_result', 'reasoning_content', 'tool_call', 'tool_result']);
assert.equal(timeline[0].content, 'Before search');
const streamed = renderToStaticMarkup(React.createElement(ToolTraceBlock, { events: timeline, tr }));
assert.equal((streamed.match(/<details\b/g) || []).length, 6);
assert.ok(streamed.indexOf('Before search') < streamed.indexOf('>Tool call<'));
assert.ok(streamed.indexOf('>Tool result<') < streamed.indexOf('After search'));

const raw = chunks.map(([data_type, text], index) => ({ type: 'intermediate_chunk', chunk_type: 'intermediate_chunk', data_type, text, time: `t${index}` }));
const user = { type: 'user_text', role: 'user', text: 'question' };
const final = { type: 'final_result', role: 'assistant', text: 'answer', reasoning_content: 'Before searchAfter search' };
const canonicalCall = { type: 'assistant_tool_calls', role: 'assistant', text: '', tool_calls: [{ id: 'call_1', function: { name: 'search', arguments: '{}' } }] };
const canonicalResult = { type: 'tool_result', role: 'tool', text: 'found', name: 'search', tool_call_id: 'call_1' };
const restored = history([user, canonicalCall, ...raw, canonicalResult, final]);
assert.equal(restored.length, 2);
assert.deepEqual(restored[1].toolEvents.map(e => e.dataType), timeline.map(e => e.dataType), 'Raw/canonical history must not duplicate tool entries');
const fallback = snapshot(restored, 'u', 's', 'a');
assert.deepEqual(history(fallback)[1].toolEvents.map(e => e.content), restored[1].toolEvents.map(e => e.content), 'Snapshots retain all process entries');
assert.equal(useFallback([user, final], fallback), true, 'A history response missing tools must not erase the streamed trace');
assert.equal(useFallback([user, canonicalCall, ...raw, canonicalResult, final], fallback), false);
const legacy = history([user, canonicalCall, canonicalResult, final]);
assert.deepEqual(legacy[1].toolEvents.map(e => e.dataType), ['tool_call', 'tool_result']);
const interrupted = history([user, ...raw]);
assert.equal(interrupted[1].content, '');
assert.equal(interrupted[1].toolEvents.length, 6, 'Tool-only interrupted turns stay visible');
const afterNextTurn = history([user, ...raw, { ...user, text: 'next question' }, { ...final, text: 'next answer' }]);
assert.equal(afterNextTurn[1].toolEvents.length, 6);
assert.equal(afterNextTurn[3].toolEvents.length, 0, 'Process entries cannot leak into the next turn');

const docCitation = { id: 'doc_1', type: 'kb_chunk', metadata: { kn_doc_id: 'document_1', doc_name: 'Policy.pdf' } };
const webCitation = { id: 'web_1', type: 'webpage', metadata: { title: 'Policy webpage', url: 'https://example.com/policy' } };
const citationsMarkup = renderToStaticMarkup(React.createElement(CitationList, { citations: [docCitation, webCitation], content: 'answer', tr, userId: 'tester' }));
assert.ok(citationsMarkup.includes('Policy.pdf'), 'Metadata-only document references must remain visible');
assert.ok(citationsMarkup.includes('/file/render?user_id=tester&amp;doc_id=document_1'));
assert.ok(citationsMarkup.includes('/file/download?user_id=tester&amp;doc_id=document_1'));
assert.ok(citationsMarkup.includes('href="https://example.com/policy"'), 'Web references must have an open-source link even without an excerpt');
const backendUrl = 'http://127.0.0.1:10706';
const crossOriginSources = renderToStaticMarkup(React.createElement(CitationList, {
  citations: [{ ...docCitation, metadata: { ...docCitation.metadata, render_url: '/file/render?user_id=tester&doc_id=document_1', download_url: '/file/download?user_id=tester&doc_id=document_1' } }, webCitation],
  content: 'answer', tr, userId: 'tester', baseUrl: backendUrl,
}));
assert.ok(crossOriginSources.includes('src="http://127.0.0.1:10706/file/render?'), 'Citation preview must load the backend, not the frontend SPA');
assert.ok(crossOriginSources.includes('href="http://127.0.0.1:10706/file/render?'), 'Open source must use the backend');
assert.ok(crossOriginSources.includes('href="http://127.0.0.1:10706/file/download?'), 'Downloads must use the backend');
assert.ok(crossOriginSources.includes('href="https://example.com/policy"'), 'External webpage URLs must stay unchanged');
assert.ok(!crossOriginSources.includes('src="/file/'));
const legacyPreview = renderToStaticMarkup(React.createElement(CitationList, {
  citations: [docCitation], content: 'answer', tr, userId: 'tester', baseUrl: `${backendUrl}/api`,
}));
assert.ok(legacyPreview.includes('src="http://127.0.0.1:10706/api/file/render?'), 'Metadata-only historic citations must use the configured API prefix');
assert.deepEqual(parseCitations({ citations: [docCitation] }).map(c => c.id), ['doc_1']);
assert.deepEqual(parseCitations([webCitation]).map(c => c.id), ['web_1']);
assert.equal(mergeCitations(parseCitations([docCitation]), parseCitations([webCitation])).length, 2, 'Multiple citation chunks append sources');
const withCitations = [{ ...final, extra: { citations: [docCitation, webCitation] } }];
assert.equal(useFallback([final], withCitations), true, 'History refresh cannot erase streamed citations');
assert.equal(history(snapshot(history(withCitations), 'u', 's', 'a'))[0].extra.citations.length, 2);
const citationRecord = { type: 'citations', data_type: 'citations', role: 'event', text: JSON.stringify([docCitation]) };
assert.equal(history([user, citationRecord, final])[1].extra.citations[0].id, 'doc_1');
assert.equal(history([user, final, citationRecord])[1].extra.citations[0].id, 'doc_1', 'Trailing citation chunks attach to the same answer');

assert.equal(historyAgent([{ ...user, agent_name: 'rag_agent' }, { ...final, agent_name: 'rag_agent' }]), 'rag_agent');
assert.equal(historyAgent([
  { ...user, agent_name: 'loop_agent' }, { ...final, agent_name: 'loop_agent' },
  { ...user, agent_name: 'rag_agent' }, { ...canonicalCall, agent_name: 'child_agent' },
  { type: 'intermediate_chunk', chunk_type: 'intermediate_chunk', agent_name: 'tool_agent', text: 'trace' },
  { ...final, agent_name: 'rag_agent' },
]), 'rag_agent', 'The most recent turn determines the selected agent');
assert.equal(historyAgent([{ ...user, agent_name: 'asr' }, { ...final, agent_name: 'voice_agent' }]), 'voice_agent');
assert.equal(historyAgent([{ ...user, agent_name: 'rag_agent' }]), 'rag_agent', 'Interrupted turns restore their requested agent');
assert.equal(historyAgent([user, canonicalCall, canonicalResult]), '', 'Tool names must not become the selected agent');
assert.equal(resolveAgent('Display Name', { custom_agent: { name: 'Display Name' } }), 'custom_agent');
assert.equal(resolveAgent('custom_agent', { custom_agent: { name: 'Display Name' } }), 'custom_agent');
const unavailable = { state: 'unavailable', message: 'Knowledge retrieval is unavailable' };
const statusMarkup = renderToStaticMarkup(React.createElement(CitationList, { citations: [], content: 'answer', tr, citationStatus: unavailable }));
assert.ok(statusMarkup.includes('Source references'));
assert.ok(statusMarkup.includes(unavailable.message));
assert.deepEqual(parseStatus(JSON.stringify({ citations: [], citation_status: unavailable })), unavailable);
assert.deepEqual(parseCitations({ citations: [], citation_status: unavailable }), []);
assert.equal(useFallback([final], [{ ...final, extra: { citation_status: unavailable } }]), true);
console.log('Process display checks passed');
