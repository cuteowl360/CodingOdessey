"""
Base Scene class - All scenes inherit from this
"""

class Scene:
    def __init__(self, game_engine):
        self.game = game_engine
    
    def on_enter(self, **kwargs):
        """Called when scene becomes active"""
        pass
    
    def on_exit(self):
        """Called when scene is left"""
        pass
    
    def handle_event(self, event):
        """Handle input events"""
        pass
    
    def update(self, dt):
        """Update scene state"""
        pass
    
    def render(self, screen):
        """Render scene"""
        pass

