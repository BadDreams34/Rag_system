import sys


class Tab:
    def __init__(self, tab_id, initial_page="HOME"):
        self.tab_id = tab_id
        self.history = [initial_page]
        self.curr_idx = 0


class BrowserState:
    def __init__(self):
        self.tabs = {}
        self.active_tab_id = None
        self.closed_tabs = []
        self.next_tab_id = 1

    def _get_active_tab(self):
        if self.active_tab_id is not None and self.active_tab_id in self.tabs:
            return self.tabs[self.active_tab_id]
        return None

    def NEW(self, page):
        tab_id = self.next_tab_id
        self.next_tab_id += 1
        self.tabs[tab_id] = Tab(tab_id, str(page))
        self.active_tab_id = tab_id

    def VISIT(self, page):
        tab = self._get_active_tab()
        if tab is None:
            return
        tab.history = tab.history[: tab.curr_idx + 1]
        tab.history.append(str(page))
        tab.curr_idx = len(tab.history) - 1

    def BACK(self, k):
        tab = self._get_active_tab()
        if tab is None:
            return
        tab.curr_idx = max(0, tab.curr_idx - k)

    def FORWARD(self, k):
        tab = self._get_active_tab()
        if tab is None:
            return
        tab.curr_idx = min(len(tab.history) - 1, tab.curr_idx + k)

    def SWITCH(self, tab_id):
        if not self.tabs:
            return
        if tab_id in self.tabs:
            self.active_tab_id = tab_id

    def CLOSE(self):
        tab = self._get_active_tab()
        if tab is None:
            return
        self.closed_tabs.append(tab)
        del self.tabs[self.active_tab_id]

        if self.tabs:
            self.active_tab_id = max(self.tabs.keys())
        else:
            self.active_tab_id = None

    def RESTORE(self):
        if not self.closed_tabs:
            return
        restored_tab = self.closed_tabs.pop()
        self.tabs[restored_tab.tab_id] = restored_tab
        self.active_tab_id = restored_tab.tab_id


def main():
    data = sys.stdin.read().strip().splitlines()
    if not data:
        return

    n = int(data[0].strip())
    state = BrowserState()

    # Initial tab 1 on HOME
    state.tabs[1] = Tab(1, "HOME")
    state.active_tab_id = 1
    state.next_tab_id = 2

    for line in data[1 : 1 + n]:
        parts = line.strip().split()
        if not parts:
            continue
        cmd = parts[0]

        if cmd == "NEW" and len(parts) >= 2:
            state.NEW(parts[1])
        elif cmd == "VISIT" and len(parts) >= 2:
            state.VISIT(parts[1])
        elif cmd == "BACK" and len(parts) >= 2:
            state.BACK(int(parts[1]))
        elif cmd == "FORWARD" and len(parts) >= 2:
            state.FORWARD(int(parts[1]))
        elif cmd == "SWITCH" and len(parts) >= 2:
            state.SWITCH(int(parts[1]))
        elif cmd == "CLOSE":
            state.CLOSE()
        elif cmd == "RESTORE":
            state.RESTORE()

    if not state.tabs:
        sys.stdout.write("EMPTY")
    else:
        open_ids = sorted(state.tabs.keys())
        sys.stdout.write(f"{len(open_ids)} {state.active_tab_id}\n")
        sys.stdout.write(" ".join(map(str, open_ids)))


if __name__ == "__main__":
    main()