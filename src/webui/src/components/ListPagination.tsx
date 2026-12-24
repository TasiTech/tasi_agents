import { useEffect, useState } from "react";
import type { TranslateFn } from "../types";

export function useListPagination<T>(items: T[], scope: string, initialPageSize = 12) {
  const [state, setState] = useState({ scope, page: 1, pageSize: initialPageSize });
  const pageSize = state.pageSize;
  const page = state.scope === scope ? Math.min(state.page, Math.max(1, Math.ceil(items.length / pageSize))) : 1;
  useEffect(() => {
    if (state.scope !== scope || state.page !== page) {
      setState((current) => ({ ...current, scope, page }));
    }
  }, [scope, page, state.scope, state.page]);
  return {
    items: items.slice((page - 1) * pageSize, page * pageSize),
    page,
    pageSize,
    total: items.length,
    onChange: (nextPage: number, nextSize: number) => setState({ scope, page: nextSize === pageSize ? nextPage : 1, pageSize: nextSize }),
  };
}

interface ListPaginationProps {
  page: number;
  pageSize: number;
  total: number;
  onChange: (page: number, pageSize: number) => void;
  tr: TranslateFn;
  disabled?: boolean;
}

export default function ListPagination({ page, pageSize, total, onChange, tr, disabled = false }: ListPaginationProps): JSX.Element {
  const pages = Math.max(1, Math.ceil(total / pageSize));
  return (
    <nav className="list-pagination" aria-label={tr("Pagination", "分页")}>
      <span className="list-pagination-total" aria-live="polite">{tr(`${total} items`, `共 ${total} 条`)}</span>
      <label>
        {tr("Per page", "每页")}
        <select aria-label={tr("Items per page", "每页条数")} value={pageSize} disabled={disabled} onChange={(event) => onChange(1, Number(event.target.value))}>
          {[12, 24, 48].map((size) => <option key={size} value={size}>{size}</option>)}
        </select>
      </label>
      <button type="button" disabled={disabled || page <= 1} onClick={() => onChange(page - 1, pageSize)}>{tr("Previous", "上一页")}</button>
      <span>{tr(`${page} / ${pages}`, `第 ${page} / ${pages} 页`)}</span>
      <button type="button" disabled={disabled || page >= pages} onClick={() => onChange(page + 1, pageSize)}>{tr("Next", "下一页")}</button>
    </nav>
  );
}
