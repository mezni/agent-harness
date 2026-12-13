import React from "react";

export const Select = React.forwardRef<
  HTMLDivElement,
  {
    value?: string;
    onValueChange?: (value: string) => void;
    className?: string;
    placeholder?: string;
    children?: React.ReactNode;
  }
>((props, ref) => {
  const { value, onValueChange, className, placeholder, children } = props;
  const classes: string[] = ["relative w-full select-none"];
  if (value) classes.push(`data-[value]=${value}`);
  if (className) classes.push(className);
  if (placeholder) classes.push(placeholder);

  return (
    <div
      role="combobox"
      aria-label="Select"
      className={classes.join(" ")}
      ref={ref}
    >
      {children}
    </div>
  );
});

Select.displayName = "Select";

export const SelectTrigger = React.forwardRef<
  HTMLDivElement,
  { className?: string }
>((props, ref) => {
  const { className } = props;
  const classes: string[] = ["absolute right-0 top-0 p-2"];
  if (className) classes.push(className);

  return <div className={classes.join(" ")} ref={ref} />;
});

SelectTrigger.displayName = "SelectTrigger";

export const SelectValue = React.forwardRef<
  HTMLDivElement,
  { placeholder: string; className?: string }
>((props, ref) => {
  const { placeholder, className } = props;
  const classes: string[] = ["placeholder-white/60", placeholder];

  return <div className={classes.join(" ")} ref={ref} />;
});

SelectValue.displayName = "SelectValue";

export const SelectContent = React.forwardRef<
  HTMLDivElement,
  { className?: string }
>((props, ref) => {
  const { className } = props;
  const classes: string[] = [
    "absolute bottom-full mt-2 w-64 max-h-[300] overflow-auto rounded bg-popover",
  ];
  if (className) classes.push(className);

  return <div className={classes.join(" ")} ref={ref} />;
});

SelectContent.displayName = "SelectContent";

export const SelectItem = React.forwardRef<
  HTMLButtonElement,
  {
    value: string;
    children: React.ReactNode;
    onValueChange: (value: string) => void;
    className?: string;
  }
>((props, ref) => {
  const { value, children, onValueChange, className } = props;
  const classes: string[] = [
    "relative w-full flex cursor-default select-none items-center rounded-md px-2 py-1.5 text-sm outline-none focus:bg-muted focus:text-foreground",
  ];
  if (className) classes.push(className);

  return (
    <button
      className={classes.join(" ")}
      onClick={() => onValueChange(value)}
      ref={ref}
    >
      {children}
    </button>
  );
});

SelectItem.displayName = "SelectItem";