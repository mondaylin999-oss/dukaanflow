import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import LandingPage from "@/app/page";
import { EmptyState } from "@/components/EmptyState";
import { formatINR, errorMessage, ApiError } from "@/lib/api";
import { t } from "@/lib/i18n";

vi.mock("next/link", () => ({
  default: ({ href, children }: { href: string; children: React.ReactNode }) => <a href={href}>{children}</a>,
}));

describe("navigation and landing", () => {
  it("shows the product promise and demo entry points", () => {
    render(<LandingPage />);
    expect(screen.getByText("Your Business Speaks. AI Gets the Work Done.")).toBeInTheDocument();
    expect(screen.getByText("Open Raj Grocery demo")).toHaveAttribute("href", "/login");
    expect(screen.getByText("Create a shop account")).toHaveAttribute("href", "/register");
  });
});

describe("inventory and empty states", () => {
  it("renders an inventory empty state", () => {
    render(<EmptyState title="No products" body="Add the first product to start tracking stock." />);
    expect(screen.getByText("No products")).toBeInTheDocument();
  });
});

describe("money and errors", () => {
  it("formats rupees from paise", () => {
    expect(formatINR(200000)).toContain("2,000");
  });

  it("surfaces API error messages", () => {
    expect(errorMessage(new ApiError(409, "Cannot confirm order"))).toBe("Cannot confirm order");
  });
});

describe("assistant copy and localization", () => {
  it("returns Hindi dashboard labels", () => {
    expect(t("hi", "assistant")).toBe("सहायक");
  });
});
