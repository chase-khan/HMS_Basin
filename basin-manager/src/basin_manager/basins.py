from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class ObjectType(Enum):
    """Enumeration of basin object types"""
    BASIN = "Basin"
    SUBBASIN = "Subbasin"
    REACH = "Reach"
    JUNCTION = "Junction"
    DIVERSION = "Diversion"
    RESERVOIR = "Reservoir"
    SOURCE = "Source"


@dataclass
class BasinObject:
    """Base class for all basin objects"""
    object_type: ObjectType
    name: str
    metadata: str
    
    def to_string(self) -> str:
        """Convert object back to basin file format"""
        return f"{self.object_type.value}: {self.name}\n{self.metadata}End:\n\n"
    
    @staticmethod
    def from_string(content: str) -> Optional['BasinObject']:
        """Parse a basin object from string content"""
        lines = content.strip().split('\n')
        if not lines or ':' not in lines[0]:
            return None
        
        # Parse header
        header_parts = lines[0].split(':', 1)
        if len(header_parts) != 2:
            return None
        
        object_type_str = header_parts[0].strip()
        name = header_parts[1].strip()
        
        # Find matching object type
        try:
            object_type = ObjectType(object_type_str)
        except ValueError:
            return None
        
        # Extract metadata (everything between header and End:)
        metadata_lines = lines[1:-1]  # Exclude header and End:
        metadata = '\n'.join(metadata_lines) + '\n' if metadata_lines else ''
        
        return BasinObject(object_type, name, metadata)


class Subbasin(BasinObject):
    """Represents a Subbasin object"""
    def __init__(self, name: str, metadata: str):
        super().__init__(ObjectType.SUBBASIN, name, metadata)


class Reach(BasinObject):
    """Represents a Reach object"""
    def __init__(self, name: str, metadata: str):
        super().__init__(ObjectType.REACH, name, metadata)


class Junction(BasinObject):
    """Represents a Junction object"""
    def __init__(self, name: str, metadata: str):
        super().__init__(ObjectType.JUNCTION, name, metadata)


class Diversion(BasinObject):
    """Represents a Diversion object"""
    def __init__(self, name: str, metadata: str):
        super().__init__(ObjectType.DIVERSION, name, metadata)


class Reservoir(BasinObject):
    """Represents a Reservoir object"""
    def __init__(self, name: str, metadata: str):
        super().__init__(ObjectType.RESERVOIR, name, metadata)


class Source(BasinObject):
    """Represents a Source object"""
    def __init__(self, name: str, metadata: str):
        super().__init__(ObjectType.SOURCE, name, metadata)


class Basin(BasinObject):
    """Represents a Basin object"""
    def __init__(self, name: str, metadata: str):
        super().__init__(ObjectType.BASIN, name, metadata)


class BasinFile:
    """Class to manage .basin files"""
    
    def __init__(self, filepath: str):
        """Initialize BasinFile with path to .basin file"""
        self.filepath = filepath
        self.objects: List[BasinObject] = []
        self.object_map: Dict[str, BasinObject] = {}
        self.preamble = ""  # Content before first object
        self.postamble = ""  # Content after last object
        
    def read(self) -> None:
        """Read and parse the .basin file"""
        with open(self.filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self._parse_content(content)
    
    def _parse_content(self, content: str) -> None:
        """Parse basin file content into objects"""
        lines = content.split('\n')
        
        current_object_lines = []
        preamble_lines = []
        in_object = False
        i = 0
        
        while i < len(lines):
            line = lines[i]
            
            # Check if this line starts a new object
            if ':' in line and not line.startswith(' ') and not line.startswith('\t'):
                # This might be an object header
                if current_object_lines:
                    # Process previous object
                    self._add_parsed_object('\n'.join(current_object_lines))
                    current_object_lines = []
                
                # Check if it's a valid object type
                header_parts = line.split(':', 1)
                if header_parts[0].strip() in [obj_type.value for obj_type in ObjectType]:
                    current_object_lines.append(line)
                    in_object = True
                else:
                    if in_object:
                        current_object_lines.append(line)
                    else:
                        preamble_lines.append(line)
            else:
                if in_object:
                    current_object_lines.append(line)
                    if line.strip() == 'End:':
                        # End of current object - process it
                        self._add_parsed_object('\n'.join(current_object_lines))
                        current_object_lines = []
                        in_object = False
                        # Skip the empty line after End: if it exists
                        if i + 1 < len(lines) and lines[i + 1].strip() == '':
                            i += 1
                else:
                    preamble_lines.append(line)
            
            i += 1
        
        # Handle any remaining content
        if current_object_lines:
            self._add_parsed_object('\n'.join(current_object_lines))
        
        self.preamble = '\n'.join(preamble_lines)

    def _add_parsed_object(self, object_str: str) -> None:
        """Parse and add a single object to the collection"""
        lines = object_str.split('\n')
        if not lines or ':' not in lines[0]:
            return
        
        # Parse header
        header_parts = lines[0].split(':', 1)
        if len(header_parts) != 2:
            return
        
        object_type_str = header_parts[0].strip()
        name = header_parts[1].strip()
        
        # Find matching object type
        try:
            object_type = ObjectType(object_type_str)
        except ValueError:
            return
        
        # Extract metadata (everything between header and End:)
        # Find the End: line and include everything between header and End:
        end_index = -1
        for idx in range(len(lines) - 1, -1, -1):
            if lines[idx].strip() == 'End:':
                end_index = idx
                break
        
        if end_index == -1:
            return
        
        # Get all lines between header and End:
        metadata_lines = lines[1:end_index]
        
        metadata = '\n'.join(metadata_lines) + '\n' if metadata_lines else ''
        
        # Create appropriate object type
        if object_type == ObjectType.SUBBASIN:
            obj = Subbasin(name, metadata)
        elif object_type == ObjectType.REACH:
            obj = Reach(name, metadata)
        elif object_type == ObjectType.JUNCTION:
            obj = Junction(name, metadata)
        elif object_type == ObjectType.DIVERSION:
            obj = Diversion(name, metadata)
        elif object_type == ObjectType.RESERVOIR:
            obj = Reservoir(name, metadata)
        elif object_type == ObjectType.SOURCE:
            obj = Source(name, metadata)
        elif object_type == ObjectType.BASIN:
            obj = Basin(name, metadata)
        else:
            return
        
        self.objects.append(obj)
        self.object_map[name] = obj

    def replace_object(self, object_name: str, metadata: str) -> bool:
        """
        Replace an existing object's metadata
        
        Args:
            object_name: Name of the object to replace
            metadata: New metadata string (should not include "End:")
            
        Returns:
            True if replacement was successful, False if object not found
        """
        if object_name not in self.object_map:
            return False
        
        obj = self.object_map[object_name]
        
        # Only strip leading and trailing whitespace, preserve internal whitespace
        metadata = metadata.strip()
        
        # Ensure metadata ends with newline
        if metadata and not metadata.endswith('\n'):
            metadata += '\n'
        
        obj.metadata = metadata
        
        return True

    def add_object(self, object_type: ObjectType, name: str, metadata: str, 
                after_object: str) -> bool:
        """
        Add a new object to the basin file
        
        Args:
            object_type: Type of object to create
            name: Name of the new object
            metadata: Metadata string (should not include "End:")
            after_object: Name of existing object to place new object after
            
        Returns:
            True if object was added successfully, False if after_object not found
        """
        if after_object not in self.object_map:
            return False
        
        # Only strip leading and trailing whitespace, preserve internal whitespace
        metadata = metadata.strip()
        
        # Ensure all metadata lines are properly indented
        metadata_lines = metadata.split('\n')
        indented_lines = []
        for line in metadata_lines:
            # Preserve empty lines but indent non-empty lines
            if line.strip():  # Non-empty line
                indented_lines.append('     ' + line.strip())
            else:  # Empty line
                indented_lines.append('')
        
        metadata = '\n'.join(indented_lines) + '\n' if indented_lines else ''
        
        # Create appropriate object type
        if object_type == ObjectType.SUBBASIN:
            new_obj = Subbasin(name, metadata)
        elif object_type == ObjectType.REACH:
            new_obj = Reach(name, metadata)
        elif object_type == ObjectType.JUNCTION:
            new_obj = Junction(name, metadata)
        elif object_type == ObjectType.DIVERSION:
            new_obj = Diversion(name, metadata)
        elif object_type == ObjectType.RESERVOIR:
            new_obj = Reservoir(name, metadata)
        elif object_type == ObjectType.SOURCE:
            new_obj = Source(name, metadata)
        elif object_type == ObjectType.BASIN:
            new_obj = Basin(name, metadata)
        else:
            return False
        
        # Find index of after_object
        after_index = -1
        for i, obj in enumerate(self.objects):
            if obj.name == after_object:
                after_index = i
                break
        
        if after_index == -1:
            return False
        
        # Insert new object after the found object
        self.objects.insert(after_index + 1, new_obj)
        self.object_map[name] = new_obj
        
        return True
        
    def get_object(self, name: str) -> Optional[BasinObject]:
        """Get an object by name"""
        return self.object_map.get(name)
    
    def remove_object(self, name: str) -> bool:
        """Remove an object by name"""
        if name not in self.object_map:
            return False
        
        obj = self.object_map[name]
        self.objects.remove(obj)
        del self.object_map[name]
        
        return True
    
    def write(self, filepath: Optional[str] = None) -> None:
        """Write the basin file"""
        if filepath is None:
            filepath = self.filepath
        
        content = self.preamble
        if content and not content.endswith('\n'):
            content += '\n'
        
        for obj in self.objects:
            content += obj.to_string()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            f.close()
    
    def list_objects(self) -> List[Tuple[str, ObjectType]]:
        """List all objects in the file"""
        return [(obj.name, obj.object_type) for obj in self.objects]
    
    def list_objects_by_type(self, object_type: ObjectType) -> List[str]:
        """List all objects of a specific type"""
        return [obj.name for obj in self.objects if obj.object_type == object_type]