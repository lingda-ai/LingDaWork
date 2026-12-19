import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { LingDaWorkCard, LingDaWorkCardState } from "./LingDaWorkCard";

describe("LingDaWorkCard", () => {
  it("adds button semantics and activates on Enter and Space when clickable", () => {
    const onClick = vi.fn();
    render(
      <LingDaWorkCard clickable onClick={onClick}>
        <span>Card body</span>
        <button type="button" onClick={(e) => e.stopPropagation()}>
          Inner
        </button>
      </LingDaWorkCard>,
    );

    const card = screen.getByRole("button", { name: /Card body/ });
    expect(card).toHaveAttribute("tabindex", "0");

    fireEvent.keyDown(card, { key: "Enter" });
    fireEvent.keyDown(card, { key: " " });
    expect(onClick).toHaveBeenCalledTimes(2);

    // Pressing Enter on an inner button must not trigger the card handler.
    const inner = screen.getByRole("button", { name: "Inner" });
    fireEvent.keyDown(inner, { key: "Enter" });
    expect(onClick).toHaveBeenCalledTimes(2);
  });

  it("applies semantic tone classes on LingDaWorkCardState", () => {
    const { rerender } = render(
      <LingDaWorkCardState tone="success">Connected</LingDaWorkCardState>,
    );
    const pill = screen.getByText("Connected");
    expect(pill.className).toMatch(/stateSuccess/);

    rerender(<LingDaWorkCardState tone="danger">Disconnected</LingDaWorkCardState>);
    expect(screen.getByText("Disconnected").className).toMatch(/stateDanger/);

    rerender(<LingDaWorkCardState tone="info">Configured</LingDaWorkCardState>);
    expect(screen.getByText("Configured").className).toMatch(/stateInfo/);
  });
});
