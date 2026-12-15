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

    function updateCount(container: HTMLElement): void {
        // The container's own textarea, not one looked up by
        // data-charsleft-field: a cloned formset row renames the textarea but
        // not the attribute.
        const field = container.querySelector("textarea");
        const maxlength = parseInt(container.dataset.maxlength ?? "", 10);
        if (!field || Number.isNaN(maxlength)) {
            return;
        }

        const charsLeft = countCharsLeft(field, maxlength);

        const current = container.querySelector(".current");
        if (current) {
            current.textContent = `${charsLeft}`;
        }

        container.classList.toggle("charsleft-overflow", charsLeft < 0);
    }

    function refreshCounters(scope: ParentNode): void {
        const containers = Array.from(scope.querySelectorAll<HTMLElement>(".charsleft"));
        if (scope instanceof HTMLElement && scope.matches(".charsleft")) {
            containers.push(scope);
        }

        containers.forEach(updateCount);
    }

    function handleEdit(event: Event): void {
        if (!(event.target instanceof HTMLTextAreaElement)) {
            return;
        }

        // Only the textarea the counter counts: edits to any other textarea a
        // project template puts in the container leave the counter alone.
        const container = event.target.closest<HTMLElement>(".charsleft");
        if (container && container.querySelector("textarea") === event.target) {
            updateCount(container);
        }
    }

    function ready(callback: () => void): void {
        if (document.readyState === "loading") {
            document.addEventListener("DOMContentLoaded", callback);
        } else {
            callback();
        }
    }

    // Listen on the document rather than on each textarea, so widgets added
    // after page load (formset rows, ajax) count without being bound.
    ["input", "change"].forEach((type) => document.addEventListener(type, handleEdit));

    // Re-sync in case the browser restored a value (bfcache, autofill) after
    // the server-rendered count was baked in.
    ready(() => {
        refreshCounters(document);
    });

    // Exposed for pages that set a field's value from a script, which fires no
    // input event, e.g. window.charsleft(row) after filling in a row.
    window.charsleft = refreshCounters;
})();
