-- All neovim configuration lives in this one file.

-- Seamless navigation between neovim windows and wezterm panes
--
-- Move to the neovim window in the given direction or, if already at the edge,
-- to the wezterm pane in that direction. The other half of this is in
-- .wezterm.lua, which passes CTRL + arrow through when neovim is in the
-- foreground.
local function navigate(wincmd, pane_direction)
  local window = vim.api.nvim_get_current_win()
  vim.cmd.wincmd(wincmd)
  local at_edge = window == vim.api.nvim_get_current_win()
  if at_edge and vim.env.WEZTERM_PANE then
    vim.system({ "wezterm", "cli", "activate-pane-direction", pane_direction })
  end
end

for wincmd, direction in pairs({ h = "Left", j = "Down", k = "Up", l = "Right" }) do
  local function go()
    navigate(wincmd, direction)
  end
  local opts = { desc = "Navigate " .. direction:lower() }
  vim.keymap.set({ "n", "x" }, "<C-" .. wincmd .. ">", go, opts)
  vim.keymap.set({ "n", "x", "i", "c", "t" }, "<C-" .. direction .. ">", go, opts)
end
