import { useEffect, useState } from "react";
import { Alert, Button, Card, DatePicker, Empty, Flex, Segmented, Select, Skeleton, Tabs, Typography } from "antd";
import zhCN from "antd/es/date-picker/locale/zh_CN";
import dayjs from "dayjs";
import "dayjs/locale/zh-cn";
import type { ApiClient } from "../api/client";
import type { UsageRankingCategory, UsageRankingLimit, UsageRankingRange, UsageRankings } from "../api/usageTypes";
import type { TranslateFn } from "../types";

interface Props {
  api: ApiClient;
  admin: boolean;
  tr: TranslateFn;
}

function chartScale(maximum: number) {
  const targetStep = Math.max(1, maximum / 4);
  const magnitude = 10 ** Math.floor(Math.log10(targetStep));
  const factor = [1, 2, 2.5, 5, 10].find((value) => value * magnitude >= targetStep) ?? 10;
  const step = Math.ceil(factor * magnitude);
  const divisions = Math.max(1, Math.ceil(maximum / step));
  return { ceiling: divisions * step, ticks: Array.from({ length: divisions + 1 }, (_, index) => index * step) };
}

function ChartTicks({ scale, grid = false }: { scale: ReturnType<typeof chartScale>; grid?: boolean }) {
  return <div className={grid ? "usage-chart-gridlines" : "usage-chart-axis"} aria-hidden="true">
    {scale.ticks.map((tick) => <span key={tick} style={{ bottom: `${tick / scale.ceiling * 100}%` }}>
      {!grid && tick.toLocaleString(undefined, { notation: "compact", maximumFractionDigits: 1 })}
    </span>)}
  </div>;
}

function RankingsChart({ rows, label }: { rows: UsageRankings["users"]; label: string }): JSX.Element {
  const scale = chartScale(rows[0].count);
  const columnWidth = Math.max(78, rows[0].count.toLocaleString().length * 8 + 16);

  return <div className="usage-chart-frame">
    <ChartTicks scale={scale} />
    <div className="usage-chart-scroll" tabIndex={0} role="region" aria-label={label}>
      <div className="usage-chart-plot" style={{ minWidth: rows.length * columnWidth }}>
        <ChartTicks scale={scale} grid />
        <dl className="usage-chart-columns" style={{ gridTemplateColumns: `repeat(${rows.length}, minmax(0, 1fr))` }}>
          {rows.map(({ name, owner, count }, index) => (
            <div className="usage-chart-column" key={JSON.stringify([index, owner, name])}>
              <dt title={owner ? `${name} · ${owner}` : name}>
                <span>{name}</span>{owner && <small>{owner}</small>}
              </dt>
              <dd>
                <div className="usage-chart-bar" style={{ height: `${count / scale.ceiling * 100}%` }}>
                  <strong>{count.toLocaleString()}</strong>
                </div>
              </dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  </div>;
}

function TrendChart({ trend, category, label }: {
  trend: UsageRankings["trend"];
  category: UsageRankingCategory;
  label: string;
}): JSX.Element {
  const scale = chartScale(Math.max(...trend.map((row) => row[category])));
  const points = trend.map((row, index) => ({
    day: row.day,
    count: row[category].toLocaleString(),
    x: trend.length === 1 ? 50 : 9 + 82 * index / (trend.length - 1),
    y: 100 * (1 - row[category] / scale.ceiling),
  }));
  const line = points.map(({ x, y }) => `${x},${y}`).join(" ");
  const spansYears = points[0].day.slice(0, 4) !== points[points.length - 1].day.slice(0, 4);
  const tickCount = Math.min(spansYears ? 3 : 4, points.length);
  const dateTicks = Array.from({ length: tickCount }, (_, index) => points[
    tickCount === 1 ? 0 : Math.round(index * (points.length - 1) / (tickCount - 1))
  ]);
  return <div className="usage-chart-frame">
    <ChartTicks scale={scale} />
    <div className="usage-trend" role="img" aria-label={`${label} · ${points.map(({ day, count }) => `${day} ${count}`).join(" · ")}`}>
      <div className="usage-chart-plot usage-trend-plot" aria-hidden="true">
        <ChartTicks scale={scale} grid />
        {points.length > 1 && <svg viewBox="0 0 100 100" preserveAspectRatio="none">
          <polygon className="usage-trend-fill" points={`${points[0].x},100 ${line} ${points[points.length - 1].x},100`} />
          <polyline className="usage-trend-line" points={line} vectorEffect="non-scaling-stroke" />
        </svg>}
        {points.map(({ day, x, y, count }) => <span key={day} className="usage-trend-point"
          style={{ left: `${x}%`, top: `${y}%` }} title={`${day} · ${count}`} />)}
      </div>
      <div className="usage-trend-dates" aria-hidden="true">
        {dateTicks.map(({ day, x }) => <span key={day} style={{ left: `${x}%` }}>{day.slice(spansYears ? 2 : 5)}</span>)}
      </div>
    </div>
  </div>;
}

export default function UsagePage({ api, admin, tr }: Props): JSX.Element {
  const [range, setRange] = useState<UsageRankingRange>();
  const [limit, setLimit] = useState<UsageRankingLimit>(5);
  const [rankings, setRankings] = useState<UsageRankings>();
  const [revision, setRevision] = useState(0);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [nodes, setNodes] = useState<string[]>();
  const [selectedNode, setSelectedNode] = useState("");
  const [nodeError, setNodeError] = useState("");
  const node = admin ? selectedNode || nodes?.[0] || "" : "";
  const ready = !admin || nodes !== undefined;
  const visibleRange = range ?? rankings;
  const today = rankings && dayjs(rankings.day);

  useEffect(() => {
    if (!admin) return;
    let active = true;
    void api.taskNodes().then(({ nodes: available }) => {
      if (active) setNodes(available);
    }).catch((err: unknown) => {
      if (!active) return;
      setNodeError(String(err));
      setNodes([]);
    });
    return () => { active = false; };
  }, [admin, api]);

  useEffect(() => {
    if (!ready) return;
    let active = true;
    setBusy(true);
    setError("");
    void api.getUsageRankings(node, range).then((result) => {
      if (active) setRankings(result);
    }).catch((err: unknown) => {
      if (active) setError(err instanceof Error ? err.message : String(err));
    }).finally(() => {
      if (active) setBusy(false);
    });
    return () => { active = false; };
  }, [api, node, range, ready, revision]);

  const categories = [
    { key: "users", label: tr("User activity", "用户使用次数") },
    { key: "agents", label: tr("Agent executions", "Agent 使用次数") },
    { key: "knowledge_bases", label: tr("Knowledge base calls", "知识库调用次数") },
  ] as const;

  return <Flex vertical gap={12}>
    {nodeError && <Alert type="warning" showIcon message={nodeError} />}
    {error && <Alert type="error" showIcon message={error} />}
    <Card title={tr("Activity statistics", "使用统计")} extra={<Button loading={busy} onClick={() => setRevision((value) => value + 1)}>{tr("Refresh", "刷新")}</Button>}>
      <Flex align="center" wrap="wrap" gap={10}>
        <Typography.Text type="secondary" id="usage-date-range-label">{tr("Date range (UTC)", "统计日期（UTC）")}</Typography.Text>
        <DatePicker.RangePicker
          aria-labelledby="usage-date-range-label"
          allowClear={false}
          classNames={{ popup: { root: "usage-range-popup" } }}
          format="YYYY-MM-DD"
          locale={tr("en", "zh") === "zh" ? zhCN : undefined}
          placeholder={[tr("Start date", "开始日期"), tr("End date", "结束日期")]}
          style={{ width: "min(288px, 100%)" }}
          value={visibleRange ? [dayjs(visibleRange.start_date), dayjs(visibleRange.end_date)] : null}
          disabledDate={(current, { from }) => Boolean(from && Math.abs(current.diff(from, "day")) >= 366)}
          presets={today ? [
            { label: tr("Today", "今日"), value: [today, today] },
            { label: tr("This month", "本月"), value: [today.startOf("month"), today] },
          ] : undefined}
          onChange={(_, [start_date, end_date]) => {
            if (start_date && end_date) setRange({ start_date, end_date });
          }}
        />
        <Segmented<UsageRankingLimit> size="small" aria-label={tr("Ranking size", "排行数量")} value={limit} onChange={setLimit}
          options={[{ value: 5, label: "Top 5" }, { value: 10, label: "Top 10" }, { value: 20, label: "Top 20" }]} />
        {admin && !!nodes?.length && (
          <Select aria-label={tr("Execution node", "执行节点")} prefix={tr("Node", "节点")} value={node} onChange={setSelectedNode}
            style={{ width: "min(160px, 100%)" }} options={nodes.map((name) => ({ value: name, label: name }))} />
        )}
      </Flex>
      <Tabs style={{ marginTop: 8 }} items={categories.map(({ key, label }) => {
        const rows = rankings?.[key].slice(0, limit);
        const trend = rankings?.trend ?? [];
        return {
          key, label,
          children: busy ? <Skeleton active title={false} paragraph={{ rows: 5 }} />
            : !error && <div className="usage-chart-pair">
              <section className="usage-chart-panel">
                <header><h4>{tr("Ranking", "使用排行")}</h4></header>
                {rows?.length ? <RankingsChart rows={rows} label={label} />
                  : <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description={tr("No ranking data for this period", "该周期暂无排行数据")} />}
              </section>
              <section className="usage-chart-panel">
                <header>
                  <h4>{tr("Daily total", "每日总次数")}</h4>
                  {trend.length > 0 && <Typography.Text type="secondary">
                    {tr("Total", "合计")} {trend.reduce((sum, row) => sum + row[key], 0).toLocaleString()}
                  </Typography.Text>}
                </header>
                {trend.length > 0 ? <TrendChart trend={trend} category={key} label={label} />
                  : <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description={tr("No daily data", "暂无每日数据")} />}
              </section>
            </div>,
        };
      })} />
    </Card>
  </Flex>;
}
