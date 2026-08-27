import { type VariantProps, cva } from "class-variance-authority";
import type * as React from "react";
import { cn } from "@/lib/utils";

/** Rozet renkleri DURUM tasir, sus degil.
 *  Koyu temada sabit `bg-amber-100` okunmuyordu; hepsi degiskene bagli
 *  yari saydam dolgu + kendi renginde kenarlik oldu. */
const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-md border px-2 py-0.5 text-xs font-medium leading-5 transition-colors",
  {
    variants: {
      variant: {
        default: "border-transparent bg-primary text-primary-foreground",
        secondary: "border-transparent bg-secondary text-secondary-foreground",
        destructive: "border-destructive/25 bg-destructive/12 text-destructive",
        outline: "border-border text-muted-foreground",
        uyari: "border-uyari/25 bg-uyari/12 text-uyari",
        basari: "border-basari/25 bg-basari/12 text-basari",
        bilgi: "border-bilgi/25 bg-bilgi/12 text-bilgi",
        notr: "border-border bg-muted text-muted-foreground",
      },
    },
    defaultVariants: { variant: "default" },
  },
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {
  /** Metnin solunda kucuk bir durum noktasi gosterir. */
  nokta?: boolean;
}

export function Badge({ className, variant, nokta, children, ...props }: BadgeProps) {
  return (
    <div className={cn(badgeVariants({ variant }), className)} {...props}>
      {nokta && <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-current" />}
      {children}
    </div>
  );
}
export { badgeVariants };
