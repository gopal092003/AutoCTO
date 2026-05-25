"use client";

import * as React from "react";

import {
  flexRender,
  getCoreRowModel,
  useReactTable,
  type ColumnDef
} from "@tanstack/react-table";

import {
  ChevronLeft,
  ChevronRight,
  Search,
  TableProperties
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

import { Spinner } from "@/components/common/Spinner";

export interface DataTableProperties<TData, TValue> {
  readonly columns: ColumnDef<TData, TValue>[];

  readonly data: TData[];

  readonly loading?: boolean;

  readonly emptyMessage?: string;

  readonly searchPlaceholder?: string;

  readonly onSearch?: (value: string) => void;

  readonly className?: string;

  readonly toolbar?: React.ReactNode;

  readonly pageIndex?: number;

  readonly pageSize?: number;

  readonly totalItems?: number;

  readonly onNextPage?: () => void;

  readonly onPreviousPage?: () => void;

  readonly canNextPage?: boolean;

  readonly canPreviousPage?: boolean;
}

export function DataTable<TData, TValue>({
  columns,
  data,
  loading = false,
  emptyMessage = "No records available.",
  searchPlaceholder = "Search records...",
  onSearch,
  className,
  toolbar,
  pageIndex = 0,
  pageSize = 10,
  totalItems = 0,
  onNextPage,
  onPreviousPage,
  canNextPage = false,
  canPreviousPage = false
}: DataTableProperties<TData, TValue>): React.ReactElement {
  const [searchValue, setSearchValue] =
    React.useState<string>("");

  const table = useReactTable({
    data,
    columns,

    getCoreRowModel: getCoreRowModel()
  });

  const totalPages =
    totalItems > 0
      ? Math.ceil(totalItems / pageSize)
      : 1;

  const handleSearchChange = (
    event: React.ChangeEvent<HTMLInputElement>
  ): void => {
    const value = event.target.value;

    setSearchValue(value);

    if (onSearch) {
      onSearch(value);
    }
  };

  return (
    <div
      className={cn(
        "space-y-4",
        className
      )}
    >
      <div
        className={cn(
          "flex flex-col gap-4",
          "lg:flex-row lg:items-center lg:justify-between"
        )}
      >
        <div
          className={cn(
            "relative w-full max-w-md"
          )}
        >
          <Search
            className={cn(
              "absolute left-3 top-1/2",
              "h-4 w-4 -translate-y-1/2",
              "text-muted-foreground"
            )}
          />

          <input
            type="text"
            value={searchValue}
            onChange={handleSearchChange}
            placeholder={searchPlaceholder}
            className={cn(
              "flex h-10 w-full rounded-md",
              "border border-input",
              "bg-background px-10 py-2",
              "text-sm",
              "ring-offset-background",
              "placeholder:text-muted-foreground",
              "focus-visible:outline-none",
              "focus-visible:ring-2",
              "focus-visible:ring-ring",
              "focus-visible:ring-offset-2"
            )}
          />
        </div>

        {toolbar ? (
          <div
            className={cn(
              "flex items-center gap-2"
            )}
          >
            {toolbar}
          </div>
        ) : null}
      </div>

      <div
        className={cn(
          "overflow-hidden rounded-xl border border-border"
        )}
      >
        <div className="overflow-x-auto">
          <table
            className={cn(
              "w-full caption-bottom text-sm"
            )}
          >
            <thead
              className={cn(
                "border-b border-border",
                "bg-muted/40"
              )}
            >
              {table
                .getHeaderGroups()
                .map((headerGroup) => (
                  <tr
                    key={headerGroup.id}
                  >
                    {headerGroup.headers.map(
                      (header) => {
                        return (
                          <th
                            key={header.id}
                            className={cn(
                              "h-12 px-4 text-left align-middle",
                              "font-medium text-muted-foreground"
                            )}
                          >
                            {header.isPlaceholder
                              ? null
                              : flexRender(
                                  header.column
                                    .columnDef.header,
                                  header.getContext()
                                )}
                          </th>
                        );
                      }
                    )}
                  </tr>
                ))}
            </thead>

            <tbody>
              {loading ? (
                <tr>
                  <td
                    colSpan={columns.length}
                    className="h-40"
                  >
                    <Spinner
                      centered
                      label="Loading table data..."
                    />
                  </td>
                </tr>
              ) : table.getRowModel().rows
                  .length ? (
                table
                  .getRowModel()
                  .rows.map((row) => (
                    <tr
                      key={row.id}
                      data-state={
                        row.getIsSelected() &&
                        "selected"
                      }
                      className={cn(
                        "border-b border-border",
                        "transition-colors",
                        "hover:bg-muted/30"
                      )}
                    >
                      {row
                        .getVisibleCells()
                        .map((cell) => (
                          <td
                            key={cell.id}
                            className={cn(
                              "p-4 align-middle"
                            )}
                          >
                            {flexRender(
                              cell.column.columnDef
                                .cell,
                              cell.getContext()
                            )}
                          </td>
                        ))}
                    </tr>
                  ))
              ) : (
                <tr>
                  <td
                    colSpan={columns.length}
                    className={cn(
                      "h-40 text-center"
                    )}
                  >
                    <div
                      className={cn(
                        "flex flex-col items-center justify-center gap-3"
                      )}
                    >
                      <TableProperties
                        className={cn(
                          "h-8 w-8 text-muted-foreground"
                        )}
                      />

                      <p
                        className={cn(
                          "text-sm text-muted-foreground"
                        )}
                      >
                        {emptyMessage}
                      </p>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div
        className={cn(
          "flex flex-col gap-4",
          "sm:flex-row sm:items-center sm:justify-between"
        )}
      >
        <div
          className={cn(
            "text-sm text-muted-foreground"
          )}
        >
          Showing{" "}
          <span className="font-medium text-foreground">
            {data.length}
          </span>{" "}
          of{" "}
          <span className="font-medium text-foreground">
            {totalItems || data.length}
          </span>{" "}
          records
        </div>

        <div
          className={cn(
            "flex items-center gap-3"
          )}
        >
          <div
            className={cn(
              "text-sm text-muted-foreground"
            )}
          >
            Page{" "}
            <span className="font-medium text-foreground">
              {pageIndex + 1}
            </span>{" "}
            of{" "}
            <span className="font-medium text-foreground">
              {totalPages}
            </span>
          </div>

          <div
            className={cn(
              "flex items-center gap-2"
            )}
          >
            <Button
              variant="outline"
              size="icon"
              onClick={onPreviousPage}
              disabled={!canPreviousPage}
              aria-label="Previous page"
            >
              <ChevronLeft className="h-4 w-4" />
            </Button>

            <Button
              variant="outline"
              size="icon"
              onClick={onNextPage}
              disabled={!canNextPage}
              aria-label="Next page"
            >
              <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default DataTable;