import gradio as gr


def describe(subject: str) -> str:
    return f"Ready to explore: {subject.strip() or 'microscopic AI'}"


demo = gr.Interface(fn=describe, inputs="text", outputs="text")

if __name__ == "__main__":
    demo.launch()

