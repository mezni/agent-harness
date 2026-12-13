export const Table = ({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) => {
  const classes = ["table", "w-full", "rounded-lg", "border", "bg-card", "text-sm"];
  if (className) classes.push(className);

  return <table className={classes.join(" ")}>{children}</table>;
};

Table.displayName = "Table";

export const TableHeader = ({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) => {
  const classes = ["thead", "border-b", "bg-muted/50", "text-muted-foreground", "text-sm", "font-medium"];
  if (className) classes.push(className);

  return <thead className={classes.join(" ")}>{children}</thead>;
};

TableHeader.displayName = "TableHeader";

export const TableRow = ({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) => {
  const classes = ["tr", "border-b", "hover:bg-muted/30"];
  if (className) classes.push(className);

  return <tr className={classes.join(" ")}>{children}</tr>;
};

TableRow.displayName = "TableRow";

export const TableHead = ({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) => {
  const classes = ["th", "p-3", "text-left"];
  if (className) classes.push(className);

  return <th className={classes.join(" ")}>{children}</th>;
};

TableHead.displayName = "TableHead";

export const TableBody = ({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) => {
  const classes = ["tbody"];
  if (className) classes.push(className);

  return <tbody className={classes.join(" ")}>{children}</tbody>;
};

TableBody.displayName = "TableBody";

export const TableCell = ({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) => {
  const classes = ["td", "p-4"];
  if (className) classes.push(className);

  return <td className={classes.join(" ")}>{children}</td>;
};

TableCell.displayName = "TableCell";