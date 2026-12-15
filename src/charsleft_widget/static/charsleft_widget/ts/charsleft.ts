// js/charsleft.js is compiled from ts/charsleft.ts: edit the TypeScript and
// run `just tsc`; do not edit the generated JavaScript by hand.

// Declares the global this script exposes, so `window.charsleft = ...` is
// type-checked. Type-only: erased from the compiled output.
interface Window {
    charsleft: (scope: ParentNode) => void;
}

(() => {
    function countCharsLeft(field: HTMLTextAreaElement, maxlength: number): number {
        // Count Unicode code points, not UTF-16 code units, so an emoji or
        // other astral character counts as one - the way Django's max_length
        // validates (Python len() counts code points too). The result goes
        // negative when the text is too long: the field is never shortened
        // here, rejecting an over-long value is the form validation's job.
        return maxlength - Array.from(field.value).length;
    }

    function updateCount(container: HTMLElement, field: HTMLTextAreaElement, maxlength: number): void {
        const charsLeft = countCharsLeft(field, maxlength);

        const current = container.querySelector(".current");
        if (current) {
            current.textContent = `${charsLeft}`;
        }

        container.classList.toggle("charsleft-overflow", charsLeft < 0);
    }

    function addCharsleftHandlers(scope: ParentNode): void {
        const containers = Array.from(scope.querySelectorAll<HTMLElement>(".charsleft"));
        if (scope instanceof HTMLElement && scope.matches(".charsleft")) {
            containers.push(scope);
        }

        containers.forEach((container) => {
            if (container.dataset.charsleftBound) {
                return;
            }
            container.dataset.charsleftBound = "true";

            const name = container.dataset.charsleftField;
            const maxlength = parseInt(container.dataset.maxlength ?? "", 10);
            if (Number.isNaN(maxlength)) {
                return;
            }
            // Compare the property rather than build a selector from the name:
            // a quote or backslash in a form prefix would break the selector.
            const field = Array.from(container.querySelectorAll("textarea"))
                .find((textarea) => textarea.name === name);
            if (!field) {
                return;
            }

            ["input", "change"].forEach((type) => {
                field.addEventListener(type, () => {
                    updateCount(container, field, maxlength);
                });
            });

            // Re-sync immediately in case the browser restored a value
            // (bfcache, autofill) after the server-rendered count was baked in.
            updateCount(container, field, maxlength);
        });
    }

    function ready(callback: () => void): void {
        if (document.readyState === "loading") {
            document.addEventListener("DOMContentLoaded", callback);
        } else {
            callback();
        }
    }

    ready(() => {
        addCharsleftHandlers(document);
    });

    // Exposed so pages that inject markup after page load (formsets, ajax)
    // can (re)bind newly-added .charsleft widgets, e.g. window.charsleft(newRow).
    window.charsleft = addCharsleftHandlers;
})();
