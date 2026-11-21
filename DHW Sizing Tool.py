"""
DHW Sizing Tool GUI

Sizing of a Domestic Hot Water supply system using user design conditions.
The app estimates:
- qs (required peak power in W)
- Vs (recommended storage volume in m3)
- pre-heating power in W
- thermal loss estimate in W
"""

import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np


class DHWSizingApp:
	def __init__(self, root: tk.Tk) -> None:
		self.root = root
		self.root.title("Domestic Hot Water Sizing Tool")
		self.root.geometry("1200x820")
		self.root.minsize(1040, 700)

		self.plot_state = {
			"td": 2.0,
			"tp": 3.0,
			"TA": 15.0,
			"Tmax": 60.0,
			"Tu": 45.0,
		}

		self.vars = {
			"td": tk.StringVar(value="1.0"),
			"tp": tk.StringVar(value="5.0"),
			"md": tk.StringVar(value="100"),
			"Tu": tk.StringVar(value="40"),
			"TA": tk.StringVar(value="15"),
			"Tmax": tk.StringVar(value="60"),
			"Tenv": tk.StringVar(value="20"),
			"K": tk.StringVar(value="0.8"),
			"S": tk.StringVar(value="1.3"),
		}

		self.sizing_method = tk.StringVar(value="consider")

		self.result_vars = {
			"qs": tk.StringVar(value="-"),
			"Vs": tk.StringVar(value="-"),
			"q_dp": tk.StringVar(value="-"),
			"q_dd": tk.StringVar(value="-"),
			"tmp": tk.StringVar(value="-"),
			"tmd": tk.StringVar(value="-"),
			"k_wmk": tk.StringVar(value="-"),
		}

		self._style_app()
		self._build_layout()
		self._draw_graphics()

	def _style_app(self) -> None:
		style = ttk.Style()
		style.theme_use("clam")

		self.root.configure(bg="#f2f5f7")
		style.configure("Card.TFrame", background="#ffffff")
		style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground="#112d4e", background="#f2f5f7")
		style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground="#4f5d75", background="#f2f5f7")
		style.configure("Label.TLabel", font=("Segoe UI", 10), background="#ffffff")
		style.configure("Value.TLabel", font=("Segoe UI", 11, "bold"), background="#ffffff", foreground="#0a4d68")
		style.configure("Action.TButton", font=("Segoe UI", 10, "bold"))

	def _build_layout(self) -> None:
		top = ttk.Frame(self.root)
		top.pack(fill="x", padx=18, pady=(14, 8))

		ttk.Label(
			top,
			text="Domestic Hot Water Sizing Tool",
			style="Header.TLabel",
		).pack(anchor="w")

		ttk.Label(
			top,
			text="Set the design conditions, run the calculation, and review power/storage graphics.",
			style="Sub.TLabel",
		).pack(anchor="w", pady=(6, 0))

		body = ttk.Frame(self.root)
		body.pack(fill="both", expand=True, padx=18, pady=(4, 14))
		body.columnconfigure(0, weight=1)
		body.columnconfigure(1, weight=1)
		body.rowconfigure(0, weight=1)

		self._build_input_panel(body)
		self._build_output_panel(body)

	def _build_input_panel(self, parent: ttk.Frame) -> None:
		input_card = ttk.Frame(parent, style="Card.TFrame", padding=16)
		input_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
		input_card.columnconfigure(1, weight=1)

		ttk.Label(input_card, text="Design Inputs", font=("Segoe UI", 13, "bold"), background="#ffffff").grid(
			row=0, column=0, columnspan=2, sticky="w", pady=(0, 10)
		)

		fields = [
			("Supply time td (hr)", "td"),
			("Pre-heating time tp (hr)", "tp"),
			("Hot water mass md (kg)", "md"),
			("Supply temperature Tu (deg C)", "Tu"),
			("Aquiduct temperature Ta (deg C)", "TA"),
			("Set-point Tmax (deg C)", "Tmax"),
			("Room temperature Tenv (deg C)", "Tenv"),
			("Tank conductivity K (kcal/hmC)", "K"),
			("Surface area of Hot Water Heater S (m2)", "S"),
		]

		for row_i, (label_text, key) in enumerate(fields, start=1):
			ttk.Label(input_card, text=label_text, style="Label.TLabel").grid(row=row_i, column=0, sticky="w", pady=5)
			ttk.Entry(input_card, textvariable=self.vars[key], width=20).grid(row=row_i, column=1, sticky="ew", pady=5, padx=(8, 0))

		method_row = len(fields) + 1
		ttk.Label(input_card, text="Sizing Method", style="Label.TLabel").grid(row=method_row, column=0, sticky="w", pady=8)
		method_combo = ttk.Combobox(
			input_card,
			textvariable=self.sizing_method,
			values=["consider", "neglect"],
			state="readonly",
			width=18,
		)
		method_combo.grid(row=method_row, column=1, sticky="ew", pady=8, padx=(8, 0))
		method_combo.set("consider")

		button_row = len(fields) + 3
		ttk.Button(input_card, text="Calculate", style="Action.TButton", command=self.calculate).grid(
			row=button_row, column=0, sticky="ew", pady=(14, 4), padx=(0, 4)
		)
		ttk.Button(input_card, text="Reset", command=self.reset).grid(
			row=button_row, column=1, sticky="ew", pady=(14, 4), padx=(4, 0)
		)

	def _build_output_panel(self, parent: ttk.Frame) -> None:
		output_card = ttk.Frame(parent, style="Card.TFrame", padding=16)
		output_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
		output_card.rowconfigure(3, weight=1)
		output_card.columnconfigure(0, weight=1)

		ttk.Label(output_card, text="Results", font=("Segoe UI", 13, "bold"), background="#ffffff").grid(
			row=0, column=0, sticky="w", pady=(0, 10)
		)

		result_lines = [
			("Required peak power qs", "qs", "W"),
			("Recommended storage Vs", "Vs", "kg"),
			("Heat loss preheating phase q_dp", "q_dp", "W"),
			("Heat loss supply phase q_dd", "q_dd", "W"),
			("Average temperature during preheating Tmp", "tmp", "deg C"),
			("Average temperature during supply Tmd", "tmd", "deg C"),
			("Converted conductivity K", "k_wmk", "W/mK"),
		]

		line_frame = ttk.Frame(output_card, style="Card.TFrame")
		line_frame.grid(row=1, column=0, sticky="ew")
		line_frame.columnconfigure(1, weight=1)

		for idx, (label_txt, var_key, unit) in enumerate(result_lines):
			ttk.Label(line_frame, text=label_txt, style="Label.TLabel").grid(row=idx, column=0, sticky="w", pady=2)
			ttk.Label(line_frame, textvariable=self.result_vars[var_key], style="Value.TLabel").grid(
				row=idx, column=1, sticky="e", pady=2
			)
			ttk.Label(line_frame, text=unit, style="Label.TLabel").grid(row=idx, column=2, sticky="w", padx=(8, 0), pady=2)

		ttk.Label(output_card, text="Interactive Phase Plot", style="Label.TLabel").grid(
			row=2, column=0, sticky="w", pady=(14, 6)
		)

		self.canvas = tk.Canvas(
			output_card,
			width=500,
			height=320,
			bg="#f8fbff",
			highlightthickness=1,
			highlightbackground="#d0d7de",
		)
		self.canvas.grid(row=3, column=0, sticky="nsew")
		self.canvas.bind("<Configure>", lambda event: self._draw_graphics())

	def _read_inputs(self) -> dict:
		vals = {}
		for key, var in self.vars.items():
			txt = var.get().strip()
			if not txt:
				raise ValueError(f"Field '{key}' is empty")
			vals[key] = float(txt)
		return vals

	def calculate(self) -> None:
		try:
			p = self._read_inputs()
		except ValueError as exc:
			messagebox.showerror("Input error", str(exc))
			return

		td = p["td"]
		tp = p["tp"]
		md = p["md"]
		tu = p["Tu"]
		ta = p["TA"]
		tmax = p["Tmax"]
		tenv = p["Tenv"]
		k_kcal = p["K"]
		area = p["S"]

		if td <= 0 or tp <= 0 or md <= 0 or area <= 0:
			messagebox.showerror("Input error", "td, tp, md and S must be positive values.")
			return
		if tu <= ta:
			messagebox.showerror("Input error", "Tu must be greater than TA.")
			return
		if tmax <= ta:
			messagebox.showerror("Input error", "Tmax must be greater than TA.")
			return
		if tmax <= tu:
			messagebox.showerror("Input error", "Tmax must be greater than Tu.")
			return

		qs, vs_mass, q_dp, q_dd, tmp, tmd, k_wmk = self.perform_calculations(
			td, tp, md, tu, ta, tmax, tenv, k_kcal, area, self.sizing_method.get()
		)

		self.result_vars["qs"].set(f"{qs:,.1f}")
		self.result_vars["Vs"].set(f"{vs_mass:,.1f}")
		self.result_vars["q_dp"].set(f"{q_dp:,.1f}")
		self.result_vars["q_dd"].set(f"{q_dd:,.1f}")
		self.result_vars["tmp"].set(f"{tmp:.1f}")
		self.result_vars["tmd"].set(f"{tmd:.1f}")
		self.result_vars["k_wmk"].set(f"{k_wmk:,.3f}")

		self.plot_state = {
			"td": td,
			"tp": tp,
			"TA": ta,
			"Tmax": tmax,
			"Tu": tu,
		}
		self._draw_graphics()

	def perform_calculations(
		self,
		td: float,
		tp: float,
		md: float,
		tu: float,
		ta: float,
		tmax: float,
		tenv: float,
		k_kcal: float,
		area: float,
		sizing_method: str,
	) -> tuple[float, float, float, float, float, float, float]:
		# Main engineering calculation core.
		cp_water = 4186.0
		rho_water = 1000.0
		k_wmk = k_kcal * 1.163
		tp_seconds = tp * 3600.0
		td_seconds = td * 3600.0

		# Calculate intermediate temperatures for thermal losses
		tmp = (tmax + ta) / 2.0  # Average temperature during preheating
		tmd = (tu + tmax) / 2.0  # Average temperature during supply

		# Thermal losses (in W)
		q_dp = k_wmk * area * (tmp - tenv)  # Heat loss during preheating phase
		q_dd = k_wmk * area * (tmd - tenv)  # Heat loss during supply phase

		# Solve simultaneous equations based on sizing method
		if sizing_method == "consider":
			# Consider tank's thermal losses
			# Eq1: qs*(tp+td) = md*cp*(Tu-TA) + q_dp*tp + q_dd*td + rho*Vs*cp*(Tu-TA)
			# Eq2: qs*tp = q_dp*tp + rho*Vs*cp*(Tmax-TA)
			# Rearranged:
			# Eq1: qs*(tp+td) - rho*Vs*cp*(Tu-TA) = md*cp*(Tu-TA) + q_dp*tp + q_dd*td
			# Eq2: qs*tp - rho*Vs*cp*(Tmax-TA) = q_dp*tp
			# Matrix form: A @ [qs, Vs]^T = b
			a11 = tp_seconds + td_seconds
			a12 = -rho_water * cp_water * (tu - ta)
			a21 = tp_seconds
			a22 = -rho_water * cp_water * (tmax - ta)
			b1 = md * cp_water * (tu - ta) + q_dp * tp_seconds + q_dd * td_seconds
			b2 = q_dp * tp_seconds
			A = np.array([[a11, a12], [a21, a22]])
			b = np.array([b1, b2])
		else:  # neglect
			# Neglect tank's thermal losses
			# Eq1: qs*(tp+td) = md*cp*(Tu-TA) + rho*Vs*cp*(Tu-TA)
			# Eq2: qs*tp = rho*Vs*cp*(Tmax-TA)
			# Rearranged:
			# Eq1: qs*(tp+td) - rho*Vs*cp*(Tu-TA) = md*cp*(Tu-TA)
			# Eq2: qs*tp - rho*Vs*cp*(Tmax-TA) = 0
			a11 = tp_seconds + td_seconds
			a12 = -rho_water * cp_water * (tu - ta)
			a21 = tp_seconds
			a22 = -rho_water * cp_water * (tmax - ta)
			b1 = md * cp_water * (tu - ta)
			b2 = 0.0
			A = np.array([[a11, a12], [a21, a22]])
			b = np.array([b1, b2])

		# Solve linear system
		try:
			solution = np.linalg.solve(A, b)
			qs = max(solution[0], 0.0)
			vs = max(solution[1], 0.0)
		except np.linalg.LinAlgError:
			qs = 0.0
			vs = 0.0

		# Calculate additional parameters
		delta_supply = tu - ta
		delta_storage = tmax - ta
		storage_mass = rho_water * vs

		# Return: qs (W), storage mass (kg), heat losses q_dp/q_dd (W),
		# average temperatures tmp/tmd (deg C), and converted conductivity k_wmk
		return qs, storage_mass, q_dp, q_dd, tmp, tmd, k_wmk

	def _draw_graphics(self) -> None:
		if not hasattr(self, "canvas"):
			return

		self.canvas.delete("all")

		w = max(int(self.canvas.winfo_width()), 500)
		h = max(int(self.canvas.winfo_height()), 320)

		self.canvas.create_rectangle(0, 0, w, h, fill="#f8fbff", outline="")

		plot = self.plot_state
		td = max(plot["td"], 1e-6)
		tp = max(plot["tp"], 1e-6)
		ta = plot["TA"]
		tmax = plot["Tmax"]
		tu = plot["Tu"]
		total_time = tp + td
		flat_preheat_time = tp * 0.25
		rise_to_tmax_time = tp * 0.98
		drop_duration = max(min(td * 0.22, 0.5), 0.08)
		end_drop = min(tp + drop_duration, total_time)

		left = 80
		right = w - 30
		top = 35
		bottom = h - 58
		plot_w = right - left
		plot_h = bottom - top

		min_temp = min(ta, tu) - 5.0
		max_temp = max(tmax, tu) + 5.0
		if max_temp <= min_temp:
			max_temp = min_temp + 1.0

		def x_at(time_hr: float) -> float:
			return left + (time_hr / total_time) * plot_w

		def y_at(temp_c: float) -> float:
			return bottom - ((temp_c - min_temp) / (max_temp - min_temp)) * plot_h

		# Background phase regions
		self.canvas.create_rectangle(left, top, x_at(tp), bottom, fill="#fdebd6", outline="")
		self.canvas.create_rectangle(x_at(tp), top, right, bottom, fill="#dce8f7", outline="")
		self.canvas.create_line(x_at(tp), top, x_at(tp), bottom, fill="#b44545", width=2, dash=(4, 3))

		# Axes
		axis_color = "#3b5a7a"
		self.canvas.create_line(left, bottom, right + 6, bottom, arrow=tk.LAST, fill=axis_color, width=2)
		self.canvas.create_line(left, bottom, left, top - 6, arrow=tk.LAST, fill=axis_color, width=2)

		# Ticks and labels
		for temp in (ta, tmax, tu):
			y = y_at(temp)
			self.canvas.create_line(left - 5, y, left, y, fill=axis_color, width=1)
			self.canvas.create_text(left - 10, y, text=f"{temp:.0f}", anchor="e", font=("Segoe UI", 9), fill="#1d3557")

		self.canvas.create_text(left - 34, top - 4, text="T (C)", anchor="w", font=("Segoe UI", 9, "bold"), fill=axis_color)
		self.canvas.create_text(right + 2, bottom + 16, text="time (hr)", anchor="e", font=("Segoe UI", 9, "bold"), fill=axis_color)

		# Time ticks
		for time_hr, label in ((0.0, "0"), (tp, f"tp={tp:.1f}"), (total_time, f"tp+td={total_time:.1f}")):
			x = x_at(time_hr)
			self.canvas.create_line(x, bottom, x, bottom + 5, fill=axis_color, width=1)
			self.canvas.create_text(x, bottom + 18, text=label, font=("Segoe UI", 9), fill="#1d3557")

		# Phase labels
		self.canvas.create_text(
			(left + x_at(tp)) / 2,
			top + 14,
			text="PRE-HEATING SECTION",
			font=("Segoe UI", 10, "bold"),
			fill="#1f77b4",
		)
		self.canvas.create_text(
			(x_at(tp) + right) / 2,
			top + 14,
			text="SUPPLY SECTION",
			font=("Segoe UI", 10, "bold"),
			fill="#d62728",
		)
		self.canvas.create_text((left + x_at(tp)) / 2, bottom + 38, text="Pre-heating", font=("Segoe UI", 14, "bold"), fill="#1f77b4")
		self.canvas.create_text((x_at(tp) + right) / 2, bottom + 38, text="Supply", font=("Segoe UI", 14, "bold"), fill="#d62728")

		# Profile line with point markers
		profile_points = [
			(left, y_at(ta)),
			(x_at(flat_preheat_time), y_at(ta)),
			(x_at(rise_to_tmax_time), y_at(tmax)),
			(x_at(tp), y_at(tmax)),
			(x_at(end_drop), y_at(tu)),
			(right, y_at(tu)),
		]
		flat_points = [coord for point in profile_points for coord in point]
		self.canvas.create_line(*flat_points, fill="#3b7dd8", width=3, smooth=False)
		for x, y in profile_points:
			self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#3b7dd8", outline="")

		# Temperature annotations
		self.canvas.create_text(left + 6, y_at(ta) - 10, text="T_A", anchor="sw", font=("Segoe UI", 16, "bold"), fill="#111111")
		self.canvas.create_text(x_at(tp), y_at(tmax) - 12, text="T_max", anchor="s", font=("Segoe UI", 16, "bold"), fill="#111111")
		self.canvas.create_text(right - 4, y_at(tu) - 8, text="T_u", anchor="se", font=("Segoe UI", 16, "bold"), fill="#111111")

		# Real-value caption
		caption = (
			f"tp={tp:.1f} hr, td={td:.1f} hr | TA={ta:.1f} C | Tmax={tmax:.1f} C | Tu={tu:.1f} C"
		)
		self.canvas.create_text(left, 14, text=caption, anchor="w", font=("Segoe UI", 9, "bold"), fill="#244b6b")

		# Optional method hint
		method_label = "Consider losses" if self.sizing_method.get() == "consider" else "Neglect losses"
		self.canvas.create_text(right, 14, text=method_label, anchor="e", font=("Segoe UI", 9, "bold"), fill="#8b1e3f")

	def reset(self) -> None:
		defaults = {
			"td": "2.0",
			"tp": "3.0",
			"md": "300",
			"Tu": "45",
			"TA": "15",
			"Tmax": "60",
			"Tenv": "20",
			"K": "0.6",
			"S": "1.3",
		}
		for key, value in defaults.items():
			self.vars[key].set(value)

		for var in self.result_vars.values():
			var.set("-")

		self.sizing_method.set("consider")
		self._draw_graphics()


def main() -> None:
	root = tk.Tk()
	app = DHWSizingApp(root)
	_ = app
	root.mainloop()


if __name__ == "__main__":
	main()

